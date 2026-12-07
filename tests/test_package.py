"""CPU-only contract and transport tests. No real model imports or GPU experiments."""
from contextlib import redirect_stderr, redirect_stdout
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import os
from pathlib import Path
import shlex
import stat
import subprocess
import sys
import tarfile
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, Mock, patch
import zipfile

import invdestool as idt
from invdestool import Model, get_model, list_models
from invdestool._io import sha256, write_json
from invdestool.cli import main as cli
from invdestool.client import generation_example
from invdestool.download import download_model, extract_member, fetch_file, unpack_source
from invdestool.environments import check_dependency_python, dependency_plan, download_dependencies, environment_plan
from invdestool.errors import ConfigurationError, DownloadError, InferenceError
from invdestool.inputs import composition


class PackageTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(dir=os.environ.get('INVDESTOOL_TEST_TMP'))
        self.root = Path(self.temporary.name)

    def tearDown(self):
        self.temporary.cleanup()

    def model(self, name='diffcsp', **kwargs):
        return Model(name, cache_dir=self.root/'cache', **kwargs)

    def test_catalog_and_no_optional_imports(self):
        rows = list_models()
        self.assertEqual(len({r['id'] for r in rows}), len(rows))
        self.assertEqual(len([r for r in rows if r['runnable']]), 62)
        self.assertFalse(get_model('dng_flowmm')['runnable'])
        self.assertEqual(get_model('mat2seq')['id'], 'mat2seq_recovered')
        self.assertNotIn('torch', sys.modules)
        self.assertNotIn('jax', sys.modules)
        self.assertTrue(all(m['task']=='CSP' for m in list_models(task='csp')))
        with self.assertRaises(ConfigurationError):
            get_model('not-a-model')

    def test_invdesflow_al_checkpoints_use_generation_interface(self):
        checkpoints = {
            'invdesflow_al_mp20': 'CSP-mp20.ckpt',
            'invdesflow_al_mpts52': 'CSP-mpts52.ckpt',
            'invdesflow_al_perov5': 'CSP-perov5.ckpt',
            'invdesflow_al_dng': 'PretrainGenerationModel.ckpt',
        }
        self.assertEqual({card['id'] for card in list_models(family='InvDesFlow-AL')}, set(checkpoints))
        for model_id, filename in checkpoints.items():
            with self.subTest(model=model_id):
                path = self.root / filename
                path.touch()
                model = self.model(model_id, model_path=path)
                mode = {'num_atoms': 6} if model_id.endswith('_dng') else {'compositions': 'Ti2O4'}
                plan = model.generate(**mode, num_samples=2, dry_run=True)
                self.assertEqual(plan['model']['checkpoint'], filename)
                self.assertEqual(Path(plan['model_path']) / filename, path)
                self.assertEqual([row['num_atoms'] for row in plan['attempts']], [6, 6])
        self.assertNotIn('InvDesFlow-AL', {row['name'] for row in idt.list_upstream()['entries']})

    def test_public_exceptions_share_a_base(self):
        for error in (idt.ConfigurationError, idt.DownloadError, idt.InferenceError):
            self.assertTrue(issubclass(error, idt.InvDesToolError))

    def test_guides_cover_installed_entry_points_and_manual_assets(self):
        cache = self.root/'cache'
        with patch('invdestool.download.urlopen', side_effect=AssertionError('network')):
            for card in idt.list_models():
                model_id = card['id']
                with self.subTest(model=model_id):
                    info = idt.model_info(model_id, cache_dir=cache)
                    self.assertTrue(all(paper['title'] and paper['authors'] and paper['url'] for paper in info['papers']))
                    if card['family'] != 'EquiCSP':
                        self.assertTrue(all(paper['doi'] for paper in info['papers']))
                    if card['runnable']:
                        self.assertEqual(info['runtime']['profile']['id'], card['environment_profile'])
                        self.assertTrue(info['reference_runtime']['packages'])
                        self.assertTrue(all(rule['description'] for rule in info['parameters'].values()))
                        self.assertTrue(all(action['url'] for action in info['installation']['files']))
                        self.assertTrue(all(action['download_filename'] or action.get('required_files')
                                            for action in info['installation']['files']))
                        out = io.StringIO()
                        command = shlex.split(generation_example(card))
                        self.assertEqual(command[0], 'invdestool')
                        with redirect_stdout(out):
                            self.assertEqual(cli(command[1:]+['--cache-dir', str(cache)]), 0)
                        self.assertFalse(any(row['status'] == 'unsupported_input'
                                             for row in json.loads(out.getvalue())['attempts']))
                    else:
                        self.assertEqual(info['installation']['files'], [])
        self.assertFalse(cache.exists())

    def test_manual_and_bundle_download_preview(self):
        cache = self.root/'cache'
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(cli(['download', 'crysbfn_mp20', '--dry-run', '--cache-dir', str(cache)]), 0)
        preview = json.loads(out.getvalue())
        weights = preview['files'][0]
        self.assertEqual(weights['mode'], 'manual')
        self.assertEqual(weights['download_filename'], 'mp20_csp_s10.zip')
        self.assertIn('drive.google.com', weights['url'])
        self.assertEqual(Path(weights['destination']).parent, cache/'models/crysbfn/mp20/csp/crysbfn_mp20')
        for model_id, member in [('cond_mp60_calypso', 'mp60+calypso/epoch=154-step=216845.ckpt'),
                                 ('crystallm', 'cif_model_mp_20_b/ckpt.pt')]:
            action = self.model(model_id).download_plan()['files'][0]
            self.assertEqual(action['mode'], 'automatic')
            self.assertTrue(action['archive_member'].endswith(member))
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(cli(['info', 'dng_crystaldit_mp20', '--cache-dir', str(cache)]), 0)
        self.assertIn('10.1609/aaai.v40i2.37121', out.getvalue())
        self.assertIn('--num-samples 2', out.getvalue())
        self.assertNotIn('--num-atoms', out.getvalue())

    def test_saved_model_library_and_shared_runtime(self):
        cache = self.root/'cache'
        library = self.root/'library'
        group_python = self.root/'group-python'
        group_python.symlink_to(sys.executable)
        model_python = self.root/'model-python'
        model_python.symlink_to(sys.executable)
        idt.configure_models_dir(library, cache_dir=cache)
        bundle = library/'diffcsp/mp20/csp/diffcsp'
        for folder in ('source', 'data'):
            (bundle/folder).mkdir(parents=True)
        weights_only = self.model('equicsp_mp20', model_path=self.root/'equicsp')
        weights_only.configure()
        idt.configure_runtime('legacy-cu121', python=group_python, cache_dir=cache)
        shared = self.model()
        self.assertEqual((shared.model_path, shared.source_path, shared.data_path),
                         (bundle, bundle/'source', bundle/'data'))
        self.assertEqual(shared.python_origin, 'runtime_group')
        self.assertEqual(self.model('equicsp_mp20').python, str(group_python))
        self.model(python=model_python).configure()
        self.assertEqual(self.model().python, str(model_python))
        self.assertEqual(self.model('crystalite_mp20').python_origin, 'current_python')
        idt.configure_models_dir(self.root/'moved-library', cache_dir=cache)
        self.assertEqual(self.model().model_path, self.root/'moved-library/diffcsp/mp20/csp/diffcsp')
        self.assertEqual(self.model('equicsp_mp20').model_path, self.root/'equicsp')

    def test_model_library_hierarchy_and_legacy_fallback(self):
        cache = self.root/'cache'
        default_root = cache/'models'
        old_bundle = default_root/'crystalite_mp20'
        old_bundle.mkdir(parents=True)
        (old_bundle/'csp_mp20_best.pt').touch()
        self.assertEqual(self.model('crystalite_mp20').model_path, old_bundle)
        canonical = default_root/'crystalite/mp20/csp/crystalite_mp20'
        canonical.mkdir(parents=True)
        self.assertEqual(self.model('crystalite_mp20').model_path, canonical)
        self.assertEqual(self.model('crystalite_mpts52').model_path,
                         default_root/'crystalite/mpts52/csp/crystalite_mpts52')
        self.assertEqual(self.model('cond_mp60_calypso').card['training_dataset'], 'MP60+CALYPSO')
        self.assertEqual(self.model('dng_diffcsp_mp20').model_path, default_root/'diffcsp/mp20/dng/dng_diffcsp_mp20')
        subdirs = [card['bundle_subdir'].casefold() for card in idt.list_models(runnable=True)]
        self.assertEqual(len(subdirs), len(set(subdirs)))

    def test_formulas_preserve_integer_cell(self):
        self.assertEqual(composition('Li4O2'), {'3':4, '8':2})
        self.assertEqual(composition({'Li':2, '3':1, 8:1}), {'3':3, '8':1})
        for value in ('Li0O', 'Li0.5O', 'Na(Cl)', 'Xx2', {'Li':True}, {'O':0}, {119:1}):
            with self.subTest(value=value), self.assertRaises(ConfigurationError):
                composition(value)

    def test_dry_run_is_offline_and_has_no_writes(self):
        model = self.model()
        before = list(self.root.iterdir())
        with patch('urllib.request.urlopen', side_effect=AssertionError('network')), patch('subprocess.Popen', side_effect=AssertionError('child')):
            plan = model.generate(compositions=['Li2O','Si2'], num_samples=3,
                                  output_dir=self.root/'run', parameters={'step_lr':2e-5}, dry_run=True)
        self.assertEqual(len(plan['attempts']), 6)
        self.assertEqual(plan['sampling_parameters']['step_lr'], 2e-5)
        self.assertEqual(list(self.root.iterdir()), before)

    def test_invdestool_one_call_previews_csp_and_dng(self):
        cache = self.root/'cache'
        with (patch.object(Model, 'download', side_effect=AssertionError('download')),
              patch('subprocess.Popen', side_effect=AssertionError('child'))):
            csp = idt.generate('diffcsp', 'Li4O2', num_samples=2, parameters={'step_lr': 2e-5},
                              cache_dir=cache, download=True, dry_run=True)
            dng = idt.generate('dng_diffcsp_mp20', num_atoms=12, cache_dir=cache, dry_run=True)
            with self.assertRaisesRegex(idt.ConfigurationError, 'Select one physical GPU'):
                idt.generate('diffcsp', 'Li2O', cache_dir=cache, download=True)
            with self.assertRaises(idt.ConfigurationError):
                idt.generate('diffcsp', 'Li0O', gpu=0, cache_dir=cache, download=True)
        self.assertEqual([row['num_atoms'] for row in csp['attempts']], [6, 6])
        self.assertEqual(csp['sampling_parameters']['step_lr'], 2e-5)
        self.assertEqual(dng['attempts'][0]['num_atoms'], 12)
        self.assertFalse(cache.exists())

    def test_invdestool_one_call_reuses_assets_and_creates_unique_outputs(self):
        card = get_model('equicsp_mp20')
        card['files'] = []
        card['source']['required_files'] = []
        cache = self.root/'cache'
        source = self.root/'source'
        with (patch('invdestool.client.get_model', return_value=card),
              patch('invdestool.client.download_model', side_effect=lambda *args, **kwargs: source.mkdir()) as fetch):
            options = dict(cache_dir=cache, source_path=source, gpu=0, download=True)
            first = idt.generate('equicsp_mp20', 'Si53', **options)
            second = idt.generate('equicsp_mp20', 'Si53', **options)
        fetch.assert_called_once()
        self.assertIsInstance(first, idt.GenerationResult)
        self.assertEqual(first.output_dir.parent, cache/'runs')
        self.assertEqual(second.output_dir.parent, cache/'runs')
        self.assertNotEqual(first.output_dir, second.output_dir)
        self.assertEqual(first.attempts[0]['status'], 'unsupported_input')
        self.assertEqual(second.manifest['status'], 'completed')

    def test_parameters_fail_early(self):
        model = self.model()
        for params in ({'steps':4}, {'step_lr':-1}, {'step_lr':True}, {'step_lr':float('nan')}):
            with self.subTest(params=params), self.assertRaises(ConfigurationError):
                model.plan(compositions='Li2O', parameters=params)
        with self.assertRaises(ConfigurationError):
            model.plan(compositions='Li2O', batch_size=0)
        with self.assertRaises(ConfigurationError):
            model.plan(compositions='Li2O', gpu='0,1')

    def test_invdestool_inputs_and_attempts(self):
        dng = self.model('dng_diffcsp_mp20')
        plan = dng.plan(num_atoms=8, num_samples=4)
        self.assertEqual(len(plan['attempts']), 4)
        self.assertTrue(all('counts' not in r for r in plan['attempts']))
        plan = dng.plan(num_atoms=[4,8,12])
        self.assertEqual([r['num_atoms'] for r in plan['attempts']], [4,8,12])
        with self.assertRaises(ConfigurationError):
            dng.plan(num_atoms=[4,8], num_samples=3)
        with self.assertRaises(ConfigurationError):
            dng.plan(compositions='Li2O')
        with self.assertRaises(ConfigurationError):
            self.model().plan(num_atoms=8)

    def test_conditional_contracts_do_not_invent_properties(self):
        con = self.model('con_default_material_conditions')
        with self.assertRaises(ConfigurationError):
            con.plan(compositions='Li2O')
        self.assertEqual(con.plan(compositions='Li2O', conditions={'formation_energy_per_atom':-2})['attempts'][0]['conditions'], {'formation_energy_per_atom':-2})
        less = self.model('con_less_material_conditions')
        c = less.plan(compositions='Li2O', conditions={'formation_energy_per_atom':-2})['attempts'][0]['conditions']
        self.assertEqual(c['n_atom'], 3)
        self.assertNotIn('band_gap', c)
        cond = self.model('cond_mp20')
        self.assertEqual(cond.plan(compositions='C4', conditions={'pressure_GPa':10})['attempts'][0]['conditions']['pressure_GPa'], 10)
        with self.assertRaises(ConfigurationError):
            cond.plan(compositions='C4', conditions={})
        full = self.model('con_full_material_conditions')
        conditions = dict(formation_energy_per_atom=-1, band_gap=0, e_above_hull=0, spacegroup=1, crystal_system=0)
        self.assertEqual(full.plan(compositions='Si2', conditions=conditions)['attempts'][0]['conditions']['crystal_system'], 0)

    def test_unsupported_schedule_does_not_truncate(self):
        model = self.model('equicsp_mp20')
        rows = model.plan(compositions='Si53', num_samples=2)['attempts']
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]['counts'], {'14':53})
        self.assertTrue(all(r['status']=='unsupported_input' for r in rows))

    def test_model_paths_profiles_and_venv_interpreter(self):
        bundle = self.root/'bundle'; bundle.mkdir(); (bundle/'last.ckpt').write_bytes(b'weights')
        interpreter = self.root/'python-link'; interpreter.symlink_to(sys.executable)
        model = self.model(model_path=bundle/'last.ckpt', source_path=self.root/'source', python=interpreter)
        self.assertEqual(model.model_path, bundle)
        self.assertEqual(model.python, str(interpreter))
        model.configure()
        loaded = self.model()
        self.assertEqual(loaded.model_path, bundle)
        self.assertEqual(loaded.python, str(interpreter))

    def test_cli_dry_run_and_invalid_parameters(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = cli(['generate','diffcsp','--formula','Li2O','--output',str(self.root/'run'),
                        '--cache-dir',str(self.root/'cache'),'--dry-run','--param','step_lr=0.00002'])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out.getvalue())['sampling_parameters']['step_lr'], 2e-5)
        self.assertFalse((self.root/'run').exists())
        with redirect_stderr(io.StringIO()):
            code = cli(['generate','diffcsp','--formula','Li2O','--output',str(self.root/'run'),'--dry-run','--param','unknown=1'])
        self.assertEqual(code, 2)

    def test_environment_plan_covers_every_adapter_exactly_once(self):
        plan = environment_plan()
        covered = [m for p in plan['profiles'] for m in p['models']]
        self.assertEqual(len(covered), len(set(covered)))
        self.assertEqual(set(covered), {m['id'] for m in list_models(runnable=True)})
        self.assertEqual(plan['target_runtime_count'], 2)
        self.assertIn('not_installed', plan['status'])

    def test_crystaldit_unconditional_contract_and_cli(self):
        model = self.model('dng_crystaldit')
        plan = model.generate(num_samples=3, dry_run=True)
        self.assertEqual(plan['model']['id'], 'dng_crystaldit_mp20')
        self.assertEqual(plan['provided_information'], [])
        self.assertEqual([row['num_atoms'] for row in plan['attempts']], [None] * 3)
        for unsupported in ({'num_atoms': 20}, {'compositions': 'Li2O'}, {'conditions': {'spacegroup': 1}}):
            with self.assertRaises(ConfigurationError):
                model.plan(**unsupported)
        out = io.StringIO()
        with redirect_stdout(out):
            code = cli(['generate', 'dng_crystaldit_mp20', '--num-samples', '2', '--output', str(self.root/'run'),
                        '--cache-dir', str(self.root/'cache'), '--dry-run'])
        self.assertEqual(code, 0)
        self.assertEqual(len(json.loads(out.getvalue())['attempts']), 2)

    def test_crystaldit_preserves_raw_tensors_and_failed_decode_slots(self):
        from invdestool._vendor import crystaldit

        lattice = MagicMock(shape=(2, 3, 3))
        atom_features = MagicMock(shape=(2, 20, 5))
        for tensor in (lattice, atom_features):
            tensor.detach.return_value.cpu.return_value = tensor
        structure = MagicMock()
        structure.__iter__.return_value = [SimpleNamespace(specie=SimpleNamespace(Z=3))]
        structure.__len__.return_value = 1
        diffusion = Mock()
        diffusion.p_sample_loop.return_value = lattice, atom_features
        author = SimpleNamespace(CrystalGaussianDiffusion=Mock(return_value=diffusion),
                                 convert_to_structure=Mock(side_effect=[[], [structure]]))
        with patch.dict(sys.modules, {'torch': SimpleNamespace(device=str)}):
            rows, raw = crystaldit.sample(object(), author, 2, get_model('dng_crystaldit_mp20')['fixed_parameters'])
        author.CrystalGaussianDiffusion.assert_called_once_with(timesteps=1000, beta_schedule='linear')
        self.assertEqual(author.convert_to_structure.call_count, 2)
        self.assertEqual(rows[0]['status'], 'conversion_failed')
        self.assertEqual(rows[1]['num_atoms'], 1)
        self.assertIs(raw['native_atom_features'], atom_features)

    def test_guided_dao_cards_pair_generator_and_guider(self):
        standard = get_model('dao_mp20_guided')
        dedup = get_model('dao_mp20_guided_dedup')
        self.assertEqual(standard['checkpoint'], dedup['checkpoint'])
        self.assertEqual(standard['energy_checkpoint'], 'dao_p/last.ckpt')
        self.assertEqual(dedup['energy_checkpoint'], 'dao_p_dedup/last.ckpt')
        self.assertNotEqual(standard['files'][-1]['sha256'], dedup['files'][-1]['sha256'])
        plan = self.model('dao_mpts52_guided').plan(compositions='Li2O')
        self.assertEqual(plan['model']['checkpoint'], 'finetune_mpts_52/last.ckpt')
        self.assertEqual(plan['sampling_parameters'], {'step_lr': 1e-5, 'aug': 20.0})
        with self.assertRaises(ConfigurationError):
            self.model('dao_mpts52_guided').plan(compositions='Li2O', parameters={'energy_guidance': False})

    def test_every_implemented_model_has_a_valid_input_plan(self):
        for card in list_models(runnable=True):
            with self.subTest(model=card['id']):
                model=self.model(card['id'])
                conditions={k:(-1 if k=='formation_energy_per_atom' else (1 if k=='spacegroup' else 0))
                            for k in card['inputs']['required_conditions'] if k!='n_atom'}
                inputs = {}
                if card['task'] == 'CSP':
                    inputs['compositions'] = 'C4'
                elif card['inputs'].get('num_atoms'):
                    inputs['num_atoms'] = 4
                plan=model.plan(**inputs,conditions=conditions)
                self.assertEqual(len(plan['attempts']),1)
                self.assertTrue(card['files'])
                for asset in card['files']:
                    if card['backend'] == 'invdesflow_al':
                        self.assertRegex(asset['md5'], r'^[a-f0-9]{32}$')
                    else:
                        self.assertRegex(asset['sha256'], r'^[a-f0-9]{64}$')

    def test_subprocess_timeout_preserves_unknown_and_releases_child(self):
        source=self.root/'source';source.mkdir()
        script=self.root/'fixture.py'
        script.write_text('import time\ntime.sleep(5)\n')
        interpreter=self.root/'fixture-python'
        interpreter.write_text('#!/bin/sh\nexec "'+sys.executable+'" "'+str(script)+'" "$@"\n')
        interpreter.chmod(0o755)
        model=self.model(source_path=source,python=interpreter)
        model.card['files']=[]
        model.card['source']['required_files']=[]
        with self.assertRaises(InferenceError):
            model.generate(compositions='Li2O',gpu=0,timeout=0.1,output_dir=self.root/'timeout')
        manifest=json.loads((self.root/'timeout/manifest.json').read_text())
        self.assertEqual(manifest['status'],'interrupted')
        rows=json.loads((self.root/'timeout/attempts.json').read_text())
        self.assertEqual(rows[0]['status'],'runtime_unknown')

    def test_shared_source_cache_deduplicates_variants(self):
        a=self.model('crystalite_mp20')
        b=self.model('crystalite_mpts52')
        self.assertEqual(a.source_path,b.source_path)
        self.assertNotEqual(a.model_path,b.model_path)

    def test_real_worker_no_gpu_when_all_inputs_unsupported(self):
        source = self.root/'source'; source.mkdir()
        model = self.model('equicsp_mp20', source_path=source)
        model.card['files'] = []  # Transport fixture; never loads a model.
        model.card['source']['required_files']=[]
        result = model.generate(compositions='Si53', num_samples=3, gpu=0, output_dir=self.root/'run')
        self.assertEqual(result.manifest['planned_attempts'], 3)
        self.assertEqual(result.manifest['generated'], 0)
        self.assertTrue(all(r['status']=='unsupported_input' for r in result.attempts))
        self.assertFalse('torch' in result.manifest)
        with self.assertRaises(FileExistsError):
            model.generate(compositions='Si53', gpu=0, output_dir=self.root/'run')

    def test_runtime_failure_retains_attempts_without_gpu_probe(self):
        # -S removes site-packages: optional runtime imports fail before CUDA access.
        interpreter = self.root/'no-site-python'
        interpreter.write_text('#!/bin/sh\nexec "'+sys.executable+'" -S "$@"\n')
        interpreter.chmod(0o755)
        source = self.root/'source'; source.mkdir()
        model = self.model(source_path=source, python=interpreter)
        model.card['files'] = []
        model.card['source']['required_files']=[]
        with self.assertRaises(InferenceError):
            model.generate(compositions='Li2O', num_samples=2, gpu=0, output_dir=self.root/'failed')
        manifest = json.loads((self.root/'failed/manifest.json').read_text())
        self.assertEqual(manifest['status'], 'runtime_error')
        attempts = json.loads((self.root/'failed/attempts.json').read_text())
        self.assertEqual(len(attempts), 2)
        self.assertTrue(all(r['status']=='runtime_unknown' for r in attempts))


class DownloadTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = b'crystal-weight-bytes\x00'*100
        cls.ranges = []
        cls.requests = []
        archive = io.BytesIO()
        with zipfile.ZipFile(archive, 'w') as bundle:
            bundle.writestr('weights/model-a.ckpt', cls.payload)
            bundle.writestr('weights/model-b.ckpt', cls.payload[::-1])
        cls.bundle_payload = archive.getvalue()
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass
            def do_GET(self):
                cls.requests.append((self.path, self.headers.get('Range')))
                body = cls.bundle_payload if self.path == '/bundle' else cls.payload
                if self.path == '/html':
                    self.send_response(200); self.send_header('Content-Type', 'text/html'); self.end_headers(); self.wfile.write(b'<html>login</html>'); return
                offset = 0
                if 'Range' in self.headers and self.path != '/ignore-range':
                    cls.ranges.append(self.headers['Range'])
                    offset = int(self.headers['Range'].split('=')[1].split('-')[0])
                    self.send_response(206)
                    range_start = offset - 1 if self.path == '/wrong-range' else offset
                    self.send_header('Content-Range', f'bytes {range_start}-{len(body)-1}/{len(body)}')
                else:
                    self.send_response(200)
                self.send_header('Content-Length', str(len(body)-offset)); self.end_headers()
                end = offset + 113 if self.path == '/disconnect' and not offset else len(body)
                self.wfile.write(body[offset:end])
        cls.server = ThreadingHTTPServer(('127.0.0.1',0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f'http://127.0.0.1:{cls.server.server_port}'

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown(); cls.server.server_close(); cls.thread.join()

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(dir=os.environ.get('INVDESTOOL_TEST_TMP'))
        self.root = Path(self.temporary.name)
        self.asset = dict(path='model.ckpt', url=self.url+'/model', bytes=len(self.payload), sha256=hashlib.sha256(self.payload).hexdigest())

    def tearDown(self):
        self.temporary.cleanup()

    def test_hash_checked_download_and_offline_reuse(self):
        path = fetch_file(self.asset, self.root/'model.ckpt')
        self.assertEqual(path.read_bytes(), self.payload)
        with patch('invdestool.download.urlopen', side_effect=AssertionError('network')):
            self.assertEqual(fetch_file(self.asset, path), path)
        path.write_bytes(b'wrong')
        with self.assertRaises(DownloadError):
            fetch_file(self.asset, path)
        self.assertEqual(path.read_bytes(), b'wrong')

    def test_range_resume(self):
        path = self.root/'model.ckpt'
        path.with_name('model.ckpt.part').write_bytes(self.payload[:33])
        write_json(path.with_name('model.ckpt.part.json'), {k:self.asset[k] for k in ('url','sha256','bytes')})
        fetch_file(self.asset, path)
        self.assertEqual(path.read_bytes(), self.payload)
        self.assertIn('bytes=33-', self.ranges)

    def test_interrupted_response_retains_bytes_and_resumes_before_hashing(self):
        asset = dict(self.asset, url=self.url+'/disconnect')
        target = self.root/'resumable'
        with patch('invdestool.download.sha256', side_effect=AssertionError('premature SHA256')):
            with self.assertRaisesRegex(DownloadError, rf'Incomplete download \(113/{len(self.payload)} bytes\)'):
                fetch_file(asset, target)
        self.assertEqual((self.root/'resumable.part').read_bytes(), self.payload[:113])
        self.assertEqual(fetch_file(asset, target).read_bytes(), self.payload)
        self.assertIn(('/disconnect', 'bytes=113-'), self.requests)

    def test_inconsistent_range_preserves_prefix_and_ignored_range_restarts_safely(self):
        for name in ('wrong-range', 'ignore-range'):
            with self.subTest(name=name):
                asset = dict(self.asset, url=self.url+'/'+name)
                target = self.root/name
                part = self.root/f'{name}.part'
                part.write_bytes(self.payload[:37])
                write_json(self.root/f'{name}.part.json', {key: asset[key] for key in ('url', 'sha256', 'bytes')})
                if name == 'wrong-range':
                    with self.assertRaisesRegex(DownloadError, 'Inconsistent Content-Range'):
                        fetch_file(asset, target)
                    self.assertEqual(part.read_bytes(), self.payload[:37])
                else:
                    self.assertEqual(fetch_file(asset, target).read_bytes(), self.payload)

    def test_size_error_and_hash_error_are_distinct(self):
        target = self.root/'wrong'
        with self.assertRaisesRegex(DownloadError, 'Remote file size differs from the manifest'):
            fetch_file(dict(self.asset, bytes=10), target)
        self.assertFalse((self.root/'wrong.part').exists())
        with self.assertRaisesRegex(DownloadError, 'SHA256 mismatch for complete artifact'):
            fetch_file(dict(self.asset, sha256='0'*64), target)
        self.assertEqual((self.root/'wrong.part.invalid').read_bytes(), self.payload)

    def test_completed_partial_recovers_after_manifest_correction(self):
        target = self.root/'config.yaml'
        (self.root/'config.yaml.part').write_bytes(self.payload)
        write_json(self.root/'config.yaml.part.json', dict(url=self.asset['url'], bytes=123, sha256='0'*64))
        with patch('invdestool.download.urlopen', side_effect=AssertionError('network')):
            self.assertEqual(fetch_file(self.asset, target).read_bytes(), self.payload)

    def test_short_legacy_invalid_file_can_resume(self):
        target = self.root/'model.ckpt'
        (self.root/'model.ckpt.part.invalid').write_bytes(self.payload[:129])
        self.assertEqual(fetch_file(self.asset, target).read_bytes(), self.payload)
        self.assertIn(('/model', 'bytes=129-'), self.requests)

    def bundle_cards(self):
        digest = hashlib.sha256(self.bundle_payload).hexdigest()
        shared = dict(url=self.url+'/bundle', bytes=len(self.bundle_payload), sha256=digest)
        cards = []
        for name, content in (('model-a.ckpt', self.payload), ('model-b.ckpt', self.payload[::-1])):
            asset = dict(path=name, bytes=len(content), sha256=hashlib.sha256(content).hexdigest(),
                         bundle=dict(shared, member_suffix=name))
            cards.append({'files': [asset], 'source': {}})
        return cards, shared

    def test_release_bundle_is_downloaded_once_across_model_directories(self):
        cards, shared = self.bundle_cards()
        cache = self.root/'cache'
        requests_before = len(self.requests)
        for card in cards:
            name = card['files'][0]['path']
            target = self.root/Path(name).stem
            download_model(card, target, cache_dir=cache, available_only=True)
            self.assertTrue((target/name).is_file())
        self.assertEqual(self.requests[requests_before:], [('/bundle', None)])
        self.assertEqual((cache/'archives'/'sha256'/shared['sha256']).read_bytes(), self.bundle_payload)

    def test_completed_legacy_bundle_populates_shared_cache_without_network(self):
        cards, shared = self.bundle_cards()
        library = self.root/'models'
        first = library/'family'/'dataset'/'csp'/'first'
        legacy = first/'.bundles'/shared['sha256']
        legacy.parent.mkdir(parents=True)
        legacy.write_bytes(self.bundle_payload)
        with patch('invdestool.download.urlopen', side_effect=AssertionError('network')):
            download_model(cards[1], library/'family'/'dataset'/'dng'/'second', model_library=library,
                           cache_dir=self.root/'cache', available_only=True)
        self.assertEqual(legacy.read_bytes(), self.bundle_payload)

    def test_direct_files_and_data_resume_across_variants(self):
        cache = self.root/'cache'
        asset = dict(self.asset, url=self.url+'/disconnect', shared_download=True)
        card = {'files': [asset], 'source': {}, 'data_assets': [dict(asset, path='fixture.csv')]}
        first = self.root/'variant-a'
        second = self.root/'variant-b'
        requests_before = len(self.requests)
        with self.assertRaisesRegex(DownloadError, 'Incomplete download'):
            download_model(card, first, cache_dir=cache, available_only=True)
        download_model(card, second, cache_dir=cache, available_only=True)
        download_model(card, first, cache_dir=cache, available_only=True)
        self.assertEqual(self.requests[requests_before:], [('/disconnect', None), ('/disconnect', 'bytes=113-')])
        (first/asset['path']).write_bytes(b'user edit')
        self.assertEqual((second/asset['path']).read_bytes(), self.payload)
        self.assertEqual((cache/'files'/'sha256'/asset['sha256']).read_bytes(), self.payload)
        self.assertEqual((second/'source'/'data'/'fixture.csv').read_bytes(), self.payload)

    def test_catalog_marks_shared_con_cdvae_assets(self):
        cards = list_models(family='Con-CDVAE', runnable=True)
        self.assertEqual(len(cards), 6)
        for card in cards:
            self.assertTrue(all(asset['shared_download'] for asset in card['files'] + card['data_assets']))

    def test_catalog_automatic_assets_have_consistent_metadata(self):
        by_url = {}
        by_digest = {}
        for card in list_models(runnable=True):
            for asset in card['files'] + card.get('data_assets', []):
                download = asset if asset.get('url') else asset.get('bundle')
                if not download:
                    continue
                with self.subTest(model=card['id'], path=asset['path']):
                    url, size, digest = (download[key] for key in ('url', 'bytes', 'sha256'))
                    self.assertGreater(size, 0)
                    self.assertRegex(digest, r'^[a-f0-9]{64}$')
                    self.assertEqual(by_url.setdefault(url, (size, digest)), (size, digest))
                    self.assertEqual(by_digest.setdefault(digest, size), size)

    def test_direct_file_reuses_verified_legacy_variant(self):
        cache = self.root/'cache'
        library = self.root/'models'
        asset = dict(self.asset, shared_download=True)
        existing = library/'family'/'dataset'/'csp'/'old'/asset['path']
        existing.parent.mkdir(parents=True)
        existing.write_bytes(self.payload)
        new = library/'family'/'dataset'/'dng'/'new'
        with patch('invdestool.download.urlopen', side_effect=AssertionError('network')):
            download_model({'files': [asset], 'source': {}}, new, cache_dir=cache,
                           model_library=library, available_only=True)
        existing.write_bytes(b'user edit')
        self.assertEqual((new/asset['path']).read_bytes(), self.payload)
        self.assertEqual((cache/'files'/'sha256'/asset['sha256']).read_bytes(), self.payload)

    def test_source_archive_is_shared_with_custom_source_paths(self):
        source = {'archive_url': self.url+'/bundle', 'required_files': ['model-a.ckpt']}
        card = {'files': [], 'source': source}
        requests_before = len(self.requests)
        for name in ('first', 'second'):
            model = self.root/name
            checkout = model/'source'
            download_model(card, model, checkout, cache_dir=self.root/'cache')
            self.assertEqual((checkout/'model-a.ckpt').read_bytes(), self.payload)
        self.assertEqual(self.requests[requests_before:], [('/bundle', None)])

    def test_partial_legacy_bundle_keeps_its_offset_in_shared_cache(self):
        cards, shared = self.bundle_cards()
        target = self.root/'first'
        legacy = target/'.bundles'/shared['sha256']
        legacy.parent.mkdir(parents=True)
        original = legacy.with_name(legacy.name+'.part')
        original.write_bytes(self.bundle_payload[:95])
        write_json(legacy.with_name(legacy.name+'.part.json'), shared)
        download_model(cards[0], target, cache_dir=self.root/'cache', available_only=True)
        self.assertIn(('/bundle', 'bytes=95-'), self.requests)
        self.assertEqual(original.read_bytes(), self.bundle_payload[:95])

    def test_opt_in_dependencies_download_wheels_without_installing(self):
        plan = dependency_plan('legacy-cu121', '/path/to/python', self.root)
        probe = SimpleNamespace(stdout='Linux x86_64 3.10\n')
        with patch('invdestool.environments.subprocess.run', return_value=probe) as invoke:
            check_dependency_python(plan)
            result = download_dependencies(plan)
        command = invoke.call_args_list[1].args[0]
        self.assertIn('download', command)
        self.assertNotIn('install', command)
        self.assertIn('--only-binary=:all:', command)
        self.assertIn('torch==2.4.1+cu121', Path(result['requirements_file']).read_text())
        self.assertTrue(Path(result['wheelhouse']).is_dir())

    def test_dependency_platform_mismatch_is_actionable(self):
        plan = dependency_plan('modern-cu126', '/path/to/python', self.root)
        with patch('invdestool.environments.subprocess.run', return_value=SimpleNamespace(stdout='Darwin arm64 3.12\n')):
            with self.assertRaisesRegex(ConfigurationError, 'requires Linux x86_64 3.11'):
                check_dependency_python(plan)

    def test_html_and_bad_hash_are_rejected(self):
        with self.assertRaises(DownloadError):
            fetch_file(dict(self.asset,url=self.url+'/html'),self.root/'html.ckpt')
        with self.assertRaises(DownloadError):
            fetch_file(dict(self.asset,sha256='0'*64),self.root/'wrong.ckpt')
        self.assertFalse((self.root/'wrong.ckpt').exists())

    def test_partial_identity_is_not_mixed(self):
        path = self.root/'model.ckpt'
        path.with_name('model.ckpt.part').write_bytes(b'other transfer')
        with self.assertRaises(DownloadError):
            fetch_file(self.asset,path)

    def test_source_archive_cannot_escape_or_follow_symlinks(self):
        for name, symlink in [('../escape', False), ('root/link', True)]:
            archive = self.root/('link.zip' if symlink else 'escape.zip')
            with zipfile.ZipFile(archive,'w') as z:
                info = zipfile.ZipInfo(name)
                if symlink:
                    info.create_system=3;info.external_attr=(stat.S_IFLNK|0o777)<<16
                z.writestr(info,b'../../escape')
            with self.assertRaises((DownloadError,ValueError)):
                unpack_source(archive,self.root/'source')
        self.assertFalse((self.root.parent/'escape').exists())

    def test_source_unpack_and_selected_release_member(self):
        archive=self.root/'source.zip'
        with zipfile.ZipFile(archive,'w') as z:
            z.writestr('upstream-commit/module.py','VALUE=3\n')
            z.writestr('upstream-commit/weights/model.ckpt',self.payload)
        unpack_source(archive,self.root/'source')
        self.assertEqual((self.root/'source/module.py').read_text(),'VALUE=3\n')
        dest=self.root/'weights.ckpt'
        extract_member(archive,'weights/model.ckpt',self.asset,dest)
        self.assertEqual(dest.read_bytes(),self.payload)

    def test_unpinned_source_cache_requires_matching_receipt(self):
        asset={'url':self.url+'/model','path':'source.zip'}
        dest=self.root/'source.zip'
        fetch_file(asset,dest)
        fetch_file(asset,dest)
        with self.assertRaises(DownloadError):
            fetch_file(dict(asset,url=self.url+'/other'),dest)

    def test_tar_selected_member_never_extracts_other_paths(self):
        archive=self.root/'release.tar.gz'
        with tarfile.open(archive,'w:gz') as tar:
            info=tarfile.TarInfo('ckpts/model.ckpt');info.size=len(self.payload)
            tar.addfile(info,io.BytesIO(self.payload))
            bad=tarfile.TarInfo('../../bad');bad.size=3;tar.addfile(bad,io.BytesIO(b'bad'))
        dest=self.root/'model.ckpt'
        extract_member(archive,'ckpts/model.ckpt',self.asset,dest)
        self.assertEqual(dest.read_bytes(),self.payload)
        self.assertFalse((self.root.parent/'bad').exists())

    def test_manual_preflight_does_not_download_unusable_bundle(self):
        card={'files':[dict(self.asset,url=None)],'source':{},'data_files':[]}
        with patch('invdestool.download.urlopen',side_effect=AssertionError('network')), self.assertRaises(DownloadError):
            download_model(card,self.root/'model')
        self.assertFalse((self.root/'model').exists())

    def test_available_only_downloads_and_reports_manual_steps(self):
        manual = {'path': 'hparams.yaml', 'manual_url': 'https://example.org/author-release'}
        card = {'files': [self.asset, manual], 'source': {
            'repository': 'https://example.org/author', 'required_files': ['driver.py']}}
        destination = self.root/'model'
        result = download_model(card, destination, available_only=True)
        self.assertEqual((destination/'model.ckpt').read_bytes(), self.payload)
        self.assertEqual([item['kind'] for item in result['manual_required']], ['model', 'source'])
        self.assertEqual(result['manual_required'][0]['url'], manual['manual_url'])
        self.assertEqual(result['manual_required'][1]['required_files'], ['driver.py'])
        self.assertFalse((destination/'source').exists())


if __name__ == '__main__':
    unittest.main()
