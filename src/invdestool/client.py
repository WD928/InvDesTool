"""Lazy user API. Author imports, cwd changes and CUDA stay in child processes."""
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import shlex
import signal
import subprocess
import sys
import tempfile

from ._io import cache_root, inside, md5, sha256, write_json
from .catalog import get_model, parameters as validate_parameters
from .download import download_model
from .environments import (check_dependency_python, dependency_plan, download_dependencies, environment_plan,
                           runtime_python)
from .errors import ConfigurationError, InferenceError
from .inputs import requests, positive_int


@dataclass(frozen=True)
class GenerationResult:
    output_dir: Path

    @property
    def manifest(self):
        return json.loads((self.output_dir/'manifest.json').read_text())

    @property
    def attempts(self):
        return json.loads((self.output_dir/'attempts.json').read_text())

    @property
    def structures(self):
        """Successful geometry dictionaries, in original attempt order."""
        return [{k: row[k] for k in ('attempt_id', 'atomic_numbers', 'frac_coords', 'lattice')}
                for row in self.attempts if row['status'] == 'generated']

    def to_pymatgen(self):
        from pymatgen.core import Structure
        return [Structure(s['lattice'], s['atomic_numbers'], s['frac_coords']) for s in self.structures]


class Model:
    """Configured model handle, not a loaded neural network.

    ``model_path`` is a model-variant directory (or the checkpoint file).
    ``python`` selects that model's separately installed environment.
    Construction and planning never load weights or start a GPU.
    """
    def __init__(self, model_id, *, model_path=None, source_path=None, data_path=None,
                 python=None, cache_dir=None, sampling_parameters=None, extra_env=None):
        self.card = get_model(model_id)
        self.cache_dir = cache_root(cache_dir)
        profile_path = self.cache_dir/'profiles'/f"{self.card['id']}.json"
        profile = json.loads(profile_path.read_text()) if profile_path.is_file() else {}
        library_path = self.cache_dir/'model-library.json'
        library = json.loads(library_path.read_text())['models_dir'] if library_path.is_file() else None
        library_root = Path(library or self.cache_dir/'models')
        self._library_root = library_root
        flat_model = library_root/self.card['id']
        default_model = library_root/self.card.get('bundle_subdir', self.card['id'])
        if not default_model.exists() and flat_model.is_dir():
            default_model = flat_model
        selected_model = model_path or profile.get('model_path')
        path = Path(selected_model or default_model).expanduser().absolute()
        if path.is_file():
            expected = Path(self.card.get('checkpoint') or '')
            if not expected.parts or path.parts[-len(expected.parts):] != expected.parts:
                raise ConfigurationError(f"Expected checkpoint path ending in {str(expected)!r}; pass its bundle directory")
            for _ in expected.parts:
                path = path.parent
        self.model_path = path
        revision = self.card.get('source', {}).get('revision', 'local')
        default_source = self.cache_dir/'sources'/(self.card['family']+'-'+revision)
        legacy_source = self.cache_dir/'sources'/(self.card['family']+'-local')
        if not default_source.exists() and legacy_source.is_dir():
            default_source = legacy_source
        self._model_python = python or profile.get('python')
        selected_source = source_path or profile.get('source_path')
        bundled_source = self.model_path/'source'
        use_bundle = bool(library) or (selected_model and self.model_path != default_model)
        if bundled_source.is_dir() or (use_bundle and not default_source.is_dir()):
            default_source = bundled_source
        self.source_path = Path(selected_source or default_source).expanduser().absolute()
        selected_data = data_path or profile.get('data_path')
        bundled_data = self.model_path/'data'
        default_data = bundled_data if bundled_data.is_dir() else self.source_path/'data'
        self.data_path = Path(selected_data or default_data).expanduser().absolute()
        # Do not resolve the interpreter symlink: it can change a venv's sys.prefix.
        group = self.card.get('environment_profile')
        group_python = None if self._model_python else runtime_python(group, self.cache_dir)
        self.python = str(Path(self._model_python or group_python or sys.executable).expanduser().absolute())
        self.python_origin = 'model' if self._model_python else 'runtime_group' if group_python else 'current_python'
        self._configured_paths = dict(model_path=str(self.model_path) if selected_model else None,
                                      source_path=str(self.source_path) if selected_source else None,
                                      data_path=str(self.data_path) if selected_data else None,
                                      python=self.python if self._model_python else None)
        self.extra_env = dict(profile.get('extra_env') or {})
        self.extra_env.update(extra_env or {})
        for key, value in self.extra_env.items():
            if key in ('CUDA_VISIBLE_DEVICES', 'CUDA_DEVICE_ORDER', 'PROJECT_ROOT') or not isinstance(value, str):
                raise ConfigurationError(f"Invalid extra_env setting: {key}; select GPU using gpu= instead")
        self.sampling_parameters = validate_parameters(self.card, sampling_parameters)

    def configure(self):
        """Persist explicit paths in this cache only; never edit an environment."""
        profile = dict(self._configured_paths, extra_env=self.extra_env)
        write_json(self.cache_dir/'profiles'/f"{self.card['id']}.json", profile)
        return dict(profile, model_path=str(self.model_path), source_path=str(self.source_path),
                    data_path=str(self.data_path), python=self.python)

    def download_plan(self):
        """Resolve installation destinations and actions without fetching files."""
        from .download import asset_plan

        return {'model': self.card['id'], 'download_status': self.card['download_status'],
                'bundle_subdir': self.card.get('bundle_subdir'),
                'model_path': str(self.model_path), 'source_path': str(self.source_path), 'data_path': str(self.data_path),
                'files': asset_plan(self.card, self.model_path, self.source_path, self.data_path),
                'runtime_dependencies': dependency_plan(self.card.get('environment_profile'), self.python, self.cache_dir),
                'source': self.card['source'], 'manual_instructions': self.card['manual_instructions']}

    def download(self, *, timeout=30, progress=None, available_only=False, with_deps=False):
        if not self.card['runnable']:
            raise ConfigurationError(f"{self.card['id']} is listed as not integrated")
        dependencies = None
        if with_deps:
            dependencies = dependency_plan(self.card.get('environment_profile'), self.python, self.cache_dir)
            check_dependency_python(dependencies)
        options = {'available_only': True} if available_only else {}
        result = download_model(self.card, self.model_path, self.source_path, data_path=self.data_path,
                                cache_dir=self.cache_dir, model_library=self._library_root,
                                timeout=timeout, progress=progress, **options)
        self.configure()
        if dependencies:
            result['runtime_dependencies'] = download_dependencies(dependencies)
        return result

    def doctor(self, *, verify_hashes=False, check_runtime=False):
        """Check files; optional CPU-only package inspection in the selected Python."""
        checks = []
        def add(name, ok, detail):
            checks.append(dict(name=name, ok=bool(ok), detail=str(detail)))
        add('adapter', self.card['runnable'], self.card['notes'])
        add('python', Path(self.python).is_file() and os.access(self.python, os.X_OK), self.python)
        add('source', self.source_path.is_dir(), self.source_path)
        for relative in self.card.get('source', {}).get('required_files', []):
            path = inside(self.source_path, relative)
            expected = self.card['source'].get('required_file_sha256', {}).get(relative)
            add('source:'+relative, path.is_file() and (not verify_hashes or not expected or sha256(path) == expected), path)
        for asset in self.card['files']:
            path = inside(self.model_path, asset['path'])
            valid = path.is_file()
            if valid and asset.get('bytes') is not None:
                valid = path.stat().st_size == asset['bytes']
            if valid and verify_hashes and asset.get('sha256'):
                valid = sha256(path) == asset['sha256']
            elif valid and verify_hashes and asset.get('md5'):
                valid = md5(path) == asset['md5']
            add(asset['path'], valid, path)
        for relative in self.card.get('data_files', []):
            path = inside(self.data_path, relative.removeprefix('data/'))
            add(relative, path.is_file(), path)
        diagnostics = {}
        if check_runtime and checks[1]['ok']:
            modules = ['torch', 'numpy', 'pymatgen']
            if self.card.get('backend') in ('hydra_csp', 'classic_csp', 'dao_guided', 'diffcsp', 'crystalflow', 'diffcsp_carbon', 'con_conditions', 'cond_pressure', 'invdesflow_al'):
                modules += ['hydra', 'omegaconf', 'torch_geometric']
            if self.card.get('backend') == 'invdesflow_al':
                modules += ['pytorch_lightning', 'torch_scatter']
            if self.card.get('backend') == 'crystaldit':
                modules += ['timm', 'matplotlib', 'scipy', 'tqdm']
            if self.card['family'] == 'CrystalFormer':
                modules += ['jax', 'haiku']
            probe = ("import importlib.util,json,sys; print(json.dumps({'python':sys.version,"
                     "'modules':{m:importlib.util.find_spec(m) is not None for m in " + repr(modules) + "}}))")
            environment = self._environment(gpu=None)
            try:
                result = subprocess.run([self.python, '-c', probe], env=environment, text=True,
                                        capture_output=True, timeout=30, cwd=self.cache_dir if self.cache_dir.is_dir() else None)
                detail = json.loads(result.stdout.strip().splitlines()[-1]) if result.returncode == 0 else result.stderr[-2000:]
                add('runtime_modules', result.returncode == 0 and all(detail['modules'].values()), detail)
            except (OSError, subprocess.TimeoutExpired, ValueError, IndexError) as exc:
                add('runtime_modules', False, exc)
            plan = dependency_plan(self.card.get('environment_profile'), self.python, self.cache_dir)
            if plan:
                from .runtime_recipes import inspect_runtime
                # Shared profiles include optional packages for other backends.
                # Report differences separately from the model-specific checks.
                diagnostics = inspect_runtime(plan["requirements"], self.python, environment.get("PYTHONPATH"))
                diagnostics.update(recommended_python=plan["python_version"],
                                   requirements=plan["requirements"],
                                   scope="Advisory comparison with the complete shared profile")
        return {'shared_profile_comparison': diagnostics, 'model': self.card['id'], 'ready': all(c['ok'] for c in checks), 'checks': checks,
                'environment_profile': self.card.get('environment_profile'), 'python_origin': self.python_origin,
                'gpu_checked': False, 'hashes_checked': verify_hashes,
                'note': 'Module presence is not an inference smoke test. See model card validation status.'}

    def plan(self, *, compositions=None, num_atoms=None, num_samples=1, conditions=None,
             parameters=None, batch_size=None, seed=0, gpu=None, write_cifs=True, sample_ids=None,
             candidate_counts=None):
        if not self.card['runnable']:
            raise ConfigurationError(f"{self.card['id']} is not integrated: {'; '.join(self.card['notes'])}")
        if type(seed) is not int or not 0 <= seed < 2**32:
            raise ConfigurationError('seed must be an integer in 0..2**32-1')
        if gpu is not None and (not isinstance(gpu, (str, int)) or isinstance(gpu, bool) or not re.fullmatch(r'(\d+|GPU-[A-Za-z0-9-]+|MIG-[A-Za-z0-9/-]+)', str(gpu))):
            raise ConfigurationError('gpu must identify one physical index or GPU/MIG UUID')
        rows = requests(self.card, compositions, num_atoms, num_samples, conditions, sample_ids,
                        candidate_counts=candidate_counts)
        for row in rows:
            if self.card['family'] == 'EquiCSP' and (row['num_atoms'] > 52 or any(int(z) > 100 for z in row['counts'])):
                row.update(status='unsupported_input', error='Native EquiCSP saved schedule requires N<=52 and Z<=100')
            if self.card.get('backend') == 'diffcsp_carbon' and self.card['task'] == 'CSP' and set(row['counts']) != {'6'}:
                raise ConfigurationError('This Carbon checkpoint accepts carbon-only compositions')
        sampling = dict(self.sampling_parameters)
        sampling.update(parameters or {})
        sampling = validate_parameters(self.card, sampling)
        provided = [name for name in ('composition', 'num_atoms') if self.card['inputs'].get(name)]
        return dict(schema_version=1, model=self.card, attempts=rows,
                    model_path=str(self.model_path), source_path=str(self.source_path), data_path=str(self.data_path),
                    python=self.python, sampling_parameters=sampling,
                    batch_size=positive_int(batch_size if batch_size is not None else self.card['batch_size'], 'batch_size'),
                    seed=seed, gpu=str(gpu) if gpu is not None else None, write_cifs=bool(write_cifs),
                    environment_keys=sorted(self.extra_env),
                    provided_information=provided + sorted({key for row in rows for key in row['conditions']}))

    def _environment(self, gpu):
        env = os.environ.copy()
        env.update(self.extra_env)
        env.update(PYTHONDONTWRITEBYTECODE='1', PYTHONUNBUFFERED='1', CUDA_DEVICE_ORDER='PCI_BUS_ID',
                   CUDA_VISIBLE_DEVICES=str(gpu) if gpu is not None else '', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1',
                   XLA_PYTHON_CLIENT_PREALLOCATE='false')
        return env

    def generate(self, *, output_dir=None, timeout=None, dry_run=False, download=False, **kwargs):
        """Generate a fixed budget; failures remain in the returned attempt ledger.

        With no ``output_dir``, each run gets a unique directory in the cache.
        ``download=True`` allows fetching missing model assets after input validation.
        ``dry_run=True`` returns a JSON-compatible plan without downloads, writes,
        model imports, interpreter probes or GPU access.
        """
        plan = self.plan(**kwargs)
        if dry_run:
            return plan
        if plan['gpu'] is None:
            raise ConfigurationError('Select one physical GPU explicitly with gpu=; CUDA_DEVICE_ORDER is set automatically')
        if timeout is not None and (type(timeout) not in (int, float) or timeout <= 0):
            raise ConfigurationError('timeout must be positive seconds')
        output = Path(output_dir).expanduser().absolute() if output_dir is not None else None
        health = self.doctor(verify_hashes=True)
        if not health['ready'] and download:
            if output is not None and (output.exists() or output.is_symlink()):
                raise FileExistsError(f'Output directory already exists: {output}')
            self.download()
            health = self.doctor(verify_hashes=True)
        if not health['ready']:
            failed = [c['detail'] for c in health['checks'] if not c['ok']]
            raise ConfigurationError('Model is not ready; run configure/download/doctor: '+ '; '.join(failed))
        if output is None:
            runs = self.cache_dir/'runs'
            runs.mkdir(parents=True, exist_ok=True)
            output = Path(tempfile.mkdtemp(prefix=f"{self.card['id']}-", dir=runs))
        else:
            output.mkdir(parents=True, exist_ok=False)
        plan['output_dir'] = str(output)
        write_json(output/'request.json', plan)
        write_json(output/'attempts.json', plan['attempts'])
        write_json(output/'manifest.json', {'status': 'starting', 'model': self.card['id'], 'planned_attempts': len(plan['attempts'])})
        worker = Path(__file__).with_name('_worker.py')
        command = [self.python, str(worker), str(output/'request.json')]
        with (output/'runtime.log').open('w') as log:
            process = None
            try:
                process = subprocess.Popen(command, cwd=output, env=self._environment(plan['gpu']),
                                           stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
                process.wait(timeout=timeout)
            except (subprocess.TimeoutExpired, KeyboardInterrupt, OSError) as exc:
                if process is not None and process.poll() is None:
                    os.killpg(process.pid, signal.SIGTERM)
                    try:
                        process.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        os.killpg(process.pid, signal.SIGKILL)
                        process.wait()
                manifest = json.loads((output/'manifest.json').read_text())
                manifest.update(status='interrupted', error_type=type(exc).__name__, error=str(exc))
                write_json(output/'manifest.json', manifest)
                attempts = json.loads((output/'attempts.json').read_text())
                for attempt in attempts:
                    if attempt['status'] == 'planned':
                        attempt.update(status='runtime_unknown', error_type=type(exc).__name__, error=str(exc))
                write_json(output/'attempts.json', attempts)
                raise InferenceError(f'Inference interrupted; evidence saved in {output}', output) from exc
        result = GenerationResult(output)
        if process.returncode != 0:
            manifest = result.manifest
            if manifest.get('status') in ('starting', 'loading', 'running'):
                manifest.update(status='runtime_error', subprocess_exit_code=process.returncode)
                write_json(output/'manifest.json', manifest)
            raise InferenceError(f'Inference failed (exit {process.returncode}); see {output / "runtime.log"}', output)
        manifest = result.manifest
        if manifest.get('status') != 'completed':
            raise InferenceError(f'Inference did not complete; see {output}', output)
        return result


def load_model(model_id, *, download=False, **kwargs):
    """Create a lazy model handle; downloads require explicit ``download=True``."""
    model = Model(model_id, **kwargs)
    if download:
        model.download()
    return model


def configure(model_id, **paths):
    """Save model bundle paths and optional interpreter for future calls."""
    return Model(model_id, **paths).configure()


def configure_models_dir(models_dir, *, cache_dir=None):
    """Save a library organized by family, training dataset, task and model ID."""
    root = Path(models_dir).expanduser().absolute()
    if root.exists() and not root.is_dir():
        raise ConfigurationError(f'Models directory must be a directory: {root}')
    result = {'models_dir': str(root)}
    write_json(cache_root(cache_dir)/'model-library.json', result)
    return result


def generation_example(card):
    if not card['runnable']:
        return None
    command = ['invdestool', 'generate', card['id']]
    if card['task'] == 'CSP':
        command.extend(['--formula', 'C8' if card['id'] == 'diffcsp_carbon_csp' else 'Li2O'])
    elif card['inputs'].get('num_atoms'):
        command.extend(['--num-atoms', '5' if card['id'] == 'dng_diffcsp_perov' else '8'])
    else:
        command.extend(['--num-samples', '2'])
    conditions = {key: {'formation_energy_per_atom': -2.0, 'spacegroup': 1}.get(key, 0)
                  for key in card['inputs']['required_conditions'] if key != 'n_atom'}
    if conditions:
        command.extend(['--conditions', json.dumps(conditions)])
    return shlex.join(command + ['--gpu', '0', '--output', 'run01', '--dry-run'])


def model_info(model_id, **paths):
    """Return the model guide with resolved download paths and runtime recipe."""
    from .extensions import _MODELS, extension_info
    if model_id in _MODELS:
        return extension_info(model_id)
    model = Model(model_id, **paths)
    profile = next((item for item in environment_plan()['profiles']
                    if item['id'] == model.card.get('environment_profile')), None)
    if profile:
        profile = {key: value for key, value in profile.items() if key != 'models'}
    return dict(model.card, installation=model.download_plan(), runtime={
        'profile': profile, 'python': model.python, 'python_origin': model.python_origin})


def generate(model_id, compositions=None, *, num_atoms=None, num_samples=1, conditions=None,
             parameters=None, batch_size=None, seed=0, gpu=None, write_cifs=True,
             output_dir=None, timeout=None, dry_run=False, download=False,
             model_path=None, source_path=None, data_path=None, python=None, cache_dir=None,
             extra_env=None):
    """Generate crystals from compositions (CSP) or atom counts (DNG).

    Use ``dry_run=True`` to preview the request, or explicitly select a GPU to
    generate and return a ``GenerationResult``. Set ``download=True`` to allow
    fetching missing assets. The selected Python must have the model runtime.
    """
    from .extensions import _MODELS, generate_extension
    if model_id in _MODELS:
        if parameters or batch_size is not None or num_atoms is not None:
            raise ConfigurationError('Extensions use local assets and native sampler settings')
        if isinstance(compositions,list) and len(compositions)==1:
            compositions=compositions[0]
        return generate_extension(model_id,compositions,download=download,num_samples=num_samples,conditions=conditions,
                                  seed=seed,gpu=gpu,output_dir=output_dir,dry_run=dry_run,timeout=timeout,
                                  model_path=model_path,source_path=source_path,data_path=data_path,
                                  python=python,extra_env=extra_env,write_cifs=write_cifs)
    model = Model(model_id, model_path=model_path, source_path=source_path, data_path=data_path,
                  python=python, cache_dir=cache_dir, extra_env=extra_env)
    return model.generate(compositions=compositions, num_atoms=num_atoms, num_samples=num_samples,
                          conditions=conditions, parameters=parameters, batch_size=batch_size,
                          seed=seed, gpu=gpu, write_cifs=write_cifs, output_dir=output_dir,
                          timeout=timeout, dry_run=dry_run, download=download)
