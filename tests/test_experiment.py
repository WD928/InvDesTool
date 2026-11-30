"""Dataset and batch regression tests using a synthetic generation worker."""
from contextlib import redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import invdestool as idt
from invdestool._io import write_json
from invdestool.cli import main as cli


class ExperimentTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(dir=os.environ.get('INVDESTOOL_TEST_TMP'))
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.cache = self.root/'cache'

    def test_installed_demo_plan_preserves_fixed_candidate_budget(self):
        with patch('invdestool.client.subprocess.Popen', side_effect=AssertionError('worker launched')):
            out = StringIO()
            with redirect_stdout(out):
                self.assertEqual(cli(['run', 'crystalite_mp20', 'invdestool-demo', '--cache-dir', str(self.cache),
                                      '--num-samples', '3', '--batch-size', '4', '--download', '--dry-run']), 0)
        plan = json.loads(out.getvalue())
        self.assertEqual(plan['dataset']['reference_samples'], 3)
        self.assertEqual(plan['planned_batches'], 3)
        self.assertEqual(plan['sample_num_samples'], dict.fromkeys(('v5_00083', 'v5_00184', 'v5_00020'), 3))
        self.assertEqual(len(plan['attempts']), 9)
        self.assertEqual([item['sample_id'] for item in plan['attempts']][::3], ['v5_00083', 'v5_00184', 'v5_00020'])
        self.assertTrue(all('reference' not in item for item in plan['attempts']))
        self.assertFalse(self.cache.exists())

    def test_cli_uses_largest_case_budget_before_global_default(self):
        dataset = self.root/'custom.json'
        write_json(dataset, {'task': 'CSP', 'cases': [
            {'id': 'first', 'composition': 'Li2O', 'num_samples': 2},
            {'id': 'second', 'composition': 'NaCl'},
            {'id': 'third', 'composition': 'MgO', 'num_samples': 5},
        ]})
        out = StringIO()
        with redirect_stdout(out):
            self.assertEqual(cli(['run', 'crystalite_mp20', str(dataset), '--cache-dir', str(self.cache),
                                  '--num-samples', '9', '--batch-size', '5', '--dry-run']), 0)
        plan = json.loads(out.getvalue())
        self.assertEqual(plan['num_samples'], 5)
        self.assertEqual(plan['sample_num_samples'], {'first': 2, 'second': 5, 'third': 5})
        self.assertEqual(len(plan['attempts']), 12)
        self.assertEqual(plan['planned_batches'], 3)

    def test_invalid_case_candidate_budgets_are_rejected(self):
        for invalid in (0, -1, True, '2', 1.5, None):
            with self.subTest(invalid=invalid):
                with self.assertRaisesRegex(idt.ConfigurationError, "Dataset case 'bad': num_samples must be a positive integer"):
                    idt.run('diffcsp', [{'id': 'bad', 'composition': 'Li2O', 'num_samples': invalid}],
                           dry_run=True, cache_dir=self.cache)

    def test_dng_cases_can_have_distinct_sizes_and_repeated_attempts(self):
        data = [{'id': 'small', 'num_atoms': 6}, {'id': 'large', 'num_atoms': 10}]
        plan = idt.run('dng_diffcsp_mp20', data, num_samples=2, batch_size=3, dry_run=True, cache_dir=self.cache)
        rows = plan['attempts']
        self.assertEqual([(row['sample_id'], row['candidate_id'], row['num_atoms']) for row in rows],
                         [('small', 0, 6), ('small', 1, 6), ('large', 0, 10), ('large', 1, 10)])
        random = [{'id': 'random-short', 'num_samples': 1}, {'id': 'random-long', 'num_samples': 3}]
        plan = idt.run('dng_crystaldit_mp20', random, dry_run=True, cache_dir=self.cache)
        self.assertEqual([(row['sample_id'], row['num_atoms']) for row in plan['attempts']],
                         [('random-short', None)] + [('random-long', None)]*3)
        with self.assertRaisesRegex(idt.ConfigurationError, 'remove num_atoms'):
            idt.run('dng_crystaldit_mp20', data, dry_run=True, cache_dir=self.cache)

    def test_custom_dataset_rejects_duplicate_ids_before_execution(self):
        dataset = [{'id': 'shared', 'composition': 'Li2O'}, {'id': 'shared', 'composition': 'NaCl'}]
        with self.assertRaisesRegex(idt.ConfigurationError, 'unique'):
            idt.run('diffcsp', dataset, dry_run=True, cache_dir=self.cache)

    def test_file_dataset_preserves_attempts_and_match_denominator(self):
        dataset_root = self.root/'inputs'
        dataset_root.mkdir()
        (dataset_root/'ref.cif').write_text('reference fixture')
        dataset = dataset_root/'custom.json'
        write_json(dataset, {'task': 'CSP', 'cases': [
            {'id': 'lab/NaCl', 'composition': 'NaCl', 'reference': 'ref.cif', 'num_samples': 3},
            {'id': 'lab/Li2O', 'composition': 'Li2O', 'reference': 'ref.cif', 'num_samples': 2},
            {'id': 'blind', 'composition': 'MgO'},
        ]})
        output = self.root/'output'

        def simulate_worker(command, **kwargs):
            request = json.loads(Path(command[-1]).read_text())
            self.assertEqual(request['batch_size'], 4)
            self.assertNotIn('reference fixture', json.dumps(request))
            statuses = ['generated', 'generated', 'conversion_failed', 'runtime_unknown', 'conversion_failed',
                        'generated', 'generation_failed', 'generation_failed']
            rows = request['attempts']
            self.assertEqual(len(rows), len(statuses))
            self.assertEqual([(row['sample_id'], row['candidate_id']) for row in rows],
                             [(sample_id, candidate_id) for sample_id, count in
                              [('lab/NaCl', 3), ('lab/Li2O', 2), ('blind', 3)] for candidate_id in range(count)])
            for row, status in zip(rows, statuses):
                row['status'] = status
                if status == 'generated':
                    row['cif_path'] = f"cifs/{row['attempt_id']}.cif"
            write_json(output/'attempts.json', rows)
            write_json(output/'manifest.json', {'status': 'completed'})
            return type('Process', (), {'wait': lambda self, timeout: 0, 'returncode': 0})()

        comparisons = {'case_000000_0000': {'matched': False, 'normalized_rmsd': None},
                       'case_000000_0001': {'matched': True, 'normalized_rmsd': 0.12}}
        with patch('invdestool.client.Model.doctor', return_value={'ready': True}), \
                patch('invdestool.client.subprocess.Popen', side_effect=simulate_worker) as execute, \
                patch('invdestool.experiment._compare', return_value=(comparisons, None)):
            result = idt.run('diffcsp', dataset, num_samples=2, batch_size=4, gpu=0, output_dir=output, cache_dir=self.cache)
        self.assertEqual(execute.call_count, 1)
        self.assertEqual(result.metrics['planned_attempts'], 8)
        self.assertEqual(result.metrics['generation_rate'], 3/8)
        self.assertEqual(result.metrics['match_rate_at_k']['1'],
                         {'matched': 0, 'unknown': 1, 'denominator': 2, 'lower': 0, 'upper': 0.5})
        self.assertEqual(result.metrics['match_rate_at_k']['3'],
                         {'matched': 1, 'unknown': 0, 'denominator': 1, 'lower': 1, 'upper': 1})
        self.assertEqual(result.metrics['mean_best_normalized_rmsd'], 0.12)
        self.assertEqual([sample['sample_id'] for sample in result.samples], ['lab/NaCl', 'lab/Li2O', 'blind'])
        self.assertEqual([sample['num_samples'] for sample in result.samples], [3, 2, 3])
        self.assertEqual(result.samples[0]['candidates'][1]['cif_path'], 'cifs/case_000000_0001.cif')
        snapshot = json.loads((output/'dataset.json').read_text())
        self.assertEqual(snapshot['cases'][0]['reference']['cif'], 'reference fixture')
        self.assertEqual([case['num_samples'] for case in snapshot['cases']], [3, 2, 3])
