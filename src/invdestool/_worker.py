"""Private entry point executed ONLY by the selected model interpreter."""
import json
import math
import os
from pathlib import Path
import random
import sys
import time
import traceback

# Running a file works even when invdestool is not installed in the model environment.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from invdestool import __version__
from invdestool._io import sha256, write_json


def seed_all(seed):
    import numpy as np
    import torch
    random.seed(seed)
    np.random.seed(seed % 2**32)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def configure_adapters(request):
    """Redirect internal snapshots to explicit user paths, never the benchmark."""
    import importlib
    vendor = Path(__file__).with_name('_vendor')
    sys.path.insert(0, str(vendor))
    card = request['model']
    source = Path(request['source_path'])
    weights = Path(request['model_path'])
    checkpoint = weights/card['checkpoint']
    params = request['sampling_parameters']
    native = card.get('native_model')
    os.environ['PROJECT_ROOT'] = str(source)
    sys.path.insert(0, str(source))
    # Some author utils try to load their original .env with override=True.
    try:
        import dotenv
        dotenv.load_dotenv = lambda *args, **kwargs: False
    except ImportError:
        pass
    classic = importlib.import_module('csp_classic_adapters_v1')
    classic.paths = lambda name: (source, weights, checkpoint, params)
    extension = importlib.import_module('csp_extension_adapters_v1')
    extension.settings = lambda name: dict(source=source, checkpoint=checkpoint, sampling_parameters=params,
                                           python=Path(sys.executable), batch_size=request['batch_size'])
    conditional = importlib.import_module('csp_conditional_adapters_v1')
    strategy = card.get('strategy') or 'default'
    prior_strategy = 'default' if strategy == 'default' else 'full'
    conditional.settings = lambda name: dict(source=source, weights=weights, checkpoint=checkpoint,
        prior_checkpoint=weights/f'prior_{prior_strategy}-epoch=95-step=10176.ckpt',
        prior_hparams=weights/f'hparams_prior_{prior_strategy}.yaml', strategy=strategy,
        data_path=Path(request['data_path']))
    unified = importlib.import_module('benchmark_generation_v2')
    native_dng = importlib.import_module('dng_multimodel_generate_v3_2026_10_21')
    sys.modules['dng_multimodel_generate_2026_10_20'] = native_dng
    spec = dict(backend=card['backend'], native_model=native, source=str(source),
                checkpoint=str(checkpoint), config=str(weights/card['config']) if card.get('config') else None,
                task=card['task'], batch_size=request['batch_size'],
                sampling_parameters=dict(params, strategy=strategy) if card['backend'] == 'con_conditions' else params)
    if card['backend'] == 'mat2seq_recovered':
        module = importlib.import_module('mat2seq_recovered_v1')
        module.SOURCE, module.CHECKPOINT = source, checkpoint
    if card['family'] == 'Uni-3DAR':
        module = importlib.import_module('csp_extension_uni3dar')
        module.SOURCE = source
        module.PARAMETERS = params
    return classic, extension, unified, spec


def build(request):
    import torch
    card = request['model']
    backend = card['backend']
    if backend == 'crystaldit':
        from invdestool._vendor import crystaldit
        return crystaldit.build(request)
    classic, extension, unified, spec = configure_adapters(request)
    if backend == 'invdesflow_al':
        from importlib import import_module
        module = 'diffusion' if card['task'] == 'CSP' else 'diffusion_w_type'
        model_class = import_module(f'diffcsp.pl_modules.{module}').CSPDiffusion
        model = model_class.load_from_checkpoint(spec['checkpoint'], map_location='cpu', strict=True)
        if model.keep_coords or model.keep_lattice:
            raise RuntimeError('Checkpoint requests reference geometry')
        model.eval().to('cuda:0')
        return model, {}, ['Strict checkpoint loading via compatible DiffCSP model classes']
    if backend == 'dao_guided':
        from invdestool._vendor import dao_guided
        return dao_guided.build(request)
    if backend == 'classic_csp':
        _, weights, checkpoint, _ = classic.paths(card['native_model'])
        model, runtime, notes = classic.build(card['native_model'], checkpoint, weights)
        return model, runtime, notes
    if backend == 'extension_csp':
        model, runtime = extension.build(card['native_model'])
        return model, runtime, runtime.get('notes', [])
    if backend == 'hydra_csp':
        import hydra
        from omegaconf import OmegaConf
        cfg = OmegaConf.load(spec['config'])
        model = hydra.utils.instantiate(cfg.model, optim=cfg.optim, data=cfg.data, logging=cfg.logging, _recursive_=False)
        checkpoint = torch.load(spec['checkpoint'], map_location='cpu', weights_only=False)
        model.load_state_dict(checkpoint['state_dict'], strict=True)
        if model.keep_coords or model.keep_lattice:
            raise RuntimeError('Checkpoint requests reference geometry')
        if card['family'] == 'CrystalFlow' and model.pred_type:
            raise RuntimeError('CSP requires the composition-conditioned checkpoint')
        model.eval().to('cuda:0')
        return model, {}, ['Strict author checkpoint state; composition-only input']
    model, runtime = unified.build(spec)
    return model, runtime, ['Native '+backend+' adapter']


def tensor_rows(generated):
    from dng_multimodel_generate_v3_2026_10_21 import unpack
    return unpack(generated['atom_types'].detach().cpu(), generated['frac_coords'].detach().cpu(),
                  generated['lattices'].detach().cpu(), generated['num_atoms'].detach().cpu())


def sample(request, model, runtime, selected, seed):
    card = request['model']
    backend = card['backend']
    import torch
    for row in selected:
        row['num_atoms_input'] = row['num_atoms']
        if 'counts' in row:
            row['atomic_numbers_input'] = [int(z) for z, n in sorted(row['counts'].items(), key=lambda x: int(x[0])) for _ in range(n)]
    if backend == 'crystaldit':
        from invdestool._vendor import crystaldit
        return crystaldit.sample(model, runtime, len(selected), card['fixed_parameters'])
    if backend in ('hydra_csp', 'classic_csp', 'dao_guided', 'invdesflow_al'):
        from torch_geometric.data import Batch, Data
        inputs = []
        for row in selected:
            data = Data(num_atoms=row['num_atoms'], num_nodes=row['num_atoms'])
            if card['task'] == 'CSP':
                data.atom_types = torch.tensor(row['atomic_numbers_input'], dtype=torch.long)
            inputs.append(data)
        batch = Batch.from_data_list(inputs).to('cuda:0')
        if backend == 'classic_csp':
            from csp_classic_adapters_v1 import sample as native
            generated, trajectory = native(card['native_model'], model, runtime, batch, request['sampling_parameters'], seed)
        elif backend == 'dao_guided':
            generated, trajectory = model.sample(batch, energy_guidance=True, energy_model=runtime['energy_model'],
                                                 **request['sampling_parameters'])
        else:
            generated, trajectory = model.sample(batch, **request['sampling_parameters'])
        if backend == 'invdesflow_al':
            counts = generated['num_atoms'].reshape(-1)
            if counts.tolist() != [row['num_atoms'] for row in selected]:
                raise RuntimeError('InvDesFlow-AL changed the requested candidate or atom counts')
            generated = dict(generated, num_atoms=counts, atom_types=generated['atom_types'].reshape(-1))
        rows = tensor_rows(generated)
        # Preserve tensors prior to any conversion/decoding.
        raw = {k: v.detach().cpu() if torch.is_tensor(v) else v for k, v in generated.items()}
        del trajectory
        return rows, {'generated': raw}
    if backend == 'extension_csp':
        from csp_extension_adapters_v1 import sample as native
        rows, details = native(card['native_model'], model, runtime, selected, seed)
        return rows, {'rows': rows, 'details': details}
    import benchmark_generation_v2 as unified
    spec = dict(backend=backend, task=card['task'], sampling_parameters=dict(request['sampling_parameters']),
                batch_size=request['batch_size'])
    if backend == 'con_conditions':
        spec['sampling_parameters']['strategy'] = card['strategy']
    rows = unified.sample(spec, model, runtime, selected, seed)
    return rows, {'rows': rows}


def validate_geometry(value, attempt, card):
    from collections import Counter
    import numpy as np
    from pymatgen.core import Structure
    z = np.asarray(value['atomic_numbers'])
    coords, cell = np.asarray(value['frac_coords']), np.asarray(value['lattice'])
    if len(z) < 1 or not np.equal(z, z.astype(int)).all() or not ((z >= 1) & (z <= 118)).all():
        raise ValueError('Invalid generated atomic numbers')
    if coords.shape != (len(z), 3) or cell.shape != (3, 3) or not np.isfinite(coords).all() or not np.isfinite(cell).all() or abs(np.linalg.det(cell)) <= 1e-9:
        raise ValueError('Invalid generated geometry')
    if card['task'] == 'CSP':
        actual = Counter(z.astype(int).tolist())
        expected = {int(k): v for k, v in attempt['counts'].items()}
        if card['family'] == 'CrystalFormer':
            ga, ge = math.gcd(*actual.values()), math.gcd(*expected.values())
            equal = {k: v//ga for k, v in actual.items()} == {k: v//ge for k, v in expected.items()}
        else:
            equal = actual == expected
        if not equal:
            raise ValueError('Generated composition differs from the requested counts')
    elif card['inputs'].get('num_atoms', True) and len(z) != attempt.get('num_atoms_input', attempt['num_atoms']):
        raise ValueError('Generated atom count differs from the requested count')
    elif card['inputs'].get('max_atoms') is not None and len(z) > card['inputs']['max_atoms']:
        raise ValueError('Generated atom count exceeds the model slot capacity')
    return Structure(cell, z.astype(int), coords)


def main(request_path):
    request = json.loads(Path(request_path).read_text())
    out = Path(request['output_dir'])
    card = request['model']
    rows = request['attempts']
    manifest = dict(status='loading', model=card['id'], task=card['task'], planned_attempts=len(rows),
                    seed=request['seed'], batch_size=request['batch_size'], sampling_parameters=request['sampling_parameters'],
                    fixed_parameters=card.get('fixed_parameters', {}),
                    CUDA_DEVICE_ORDER=os.environ.get('CUDA_DEVICE_ORDER'), CUDA_VISIBLE_DEVICES=os.environ.get('CUDA_VISIBLE_DEVICES'),
                    package_version=__version__, reference_geometry_supplied=False, relaxed=False, trained=False,
                    sampling_seconds=0., source_path=request['source_path'], source_version=card.get('source'),
                    provided_information=request['provided_information'], condition_contract=card['inputs'],
                    request_sha256=sha256(request_path), files_sha256={})
    def commit():
        write_json(out/'attempts.json', clean(rows))
        write_json(out/'manifest.json', clean(manifest))
    try:
        for asset in card['files']:
            manifest['files_sha256'][asset['path']] = sha256(Path(request['model_path'])/asset['path'])
        commit()
        pending = [row for row in rows if row['status'] == 'planned']
        if pending:
            import numpy as np
            # The archived MatterGen spherical basis used the former np.math alias.
            # Scoped to this subprocess; does not mutate the caller's NumPy.
            if card['family'] == 'MatterGen' and not hasattr(np, 'math'):
                np.math = math
            import torch
            if os.environ.get('CUDA_DEVICE_ORDER') != 'PCI_BUS_ID' or not torch.cuda.is_available() or torch.cuda.device_count() != 1:
                raise RuntimeError('Selected runtime must see exactly one CUDA GPU; check the chosen Python and physical GPU')
            torch.cuda.set_device(0)
            seed_all(request['seed'])
            model, runtime, notes = build(request)
            manifest.update(status='running', torch=torch.__version__, cuda_build=torch.version.cuda,
                            gpu=torch.cuda.get_device_name(0), adaptations=notes)
            commit()
            for bi, start in enumerate(range(0, len(pending), request['batch_size'])):
                selected = pending[start:start+request['batch_size']]
                seed = (request['seed']+bi) % 2**32
                seed_all(seed)
                begun = time.monotonic()
                try:
                    with torch.no_grad():
                        values, raw = sample(request, model, runtime, selected, seed)
                    if len(values) != len(selected):
                        raise RuntimeError('Native sampler changed the number of attempts')
                    raw_path = out/f'batch_{bi:05d}.pt'
                    torch.save(dict(raw, attempt_ids=[r['attempt_id'] for r in selected], seed=seed), raw_path)
                    for slot, (attempt, value) in enumerate(zip(selected, values)):
                        attempt.update(value, raw_path=raw_path.name, raw_slot=slot, sampling_seed=seed)
                        if value.get('status') == 'conversion_failed':
                            continue
                        try:
                            structure = validate_geometry(value, attempt, card)
                            if request['write_cifs']:
                                cif = out/'cifs'/f"{attempt['attempt_id']}.cif"
                                cif.parent.mkdir(exist_ok=True)
                                structure.to(filename=str(cif), fmt='cif')
                                attempt['cif_path'] = str(cif.relative_to(out))
                            attempt['status'] = 'generated'
                        except Exception as exc:
                            attempt.update(status='conversion_failed', error_type=type(exc).__name__, error=str(exc))
                except Exception as exc:
                    for row in selected:
                        if row['status'] == 'planned':
                            row.update(status='generation_failed', error_type=type(exc).__name__, error=str(exc), sampling_seed=seed)
                    commit()
                    raise
                finally:
                    manifest['sampling_seconds'] += time.monotonic()-begun
                    commit()
        manifest.update(status='completed', generated=sum(r['status'] == 'generated' for r in rows),
                        failed=sum(r['status'] != 'generated' for r in rows))
        commit()
    except Exception as exc:
        for row in rows:
            if row['status'] == 'planned':
                row.update(status='runtime_unknown', error_type=type(exc).__name__, error=str(exc))
        manifest.update(status='runtime_error', error_type=type(exc).__name__, error=str(exc))
        commit()
        traceback.print_exc()
        return 1
    return 0


def clean(value):
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if isinstance(value, dict):
        return {str(k): clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean(v) for v in value]
    return value


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
