"""A single entry point for dataset-driven generation and evaluation."""
from collections import Counter
import json
from pathlib import Path
from statistics import mean
import subprocess

from ._io import sha256, write_json
from ._match import MATCHER_SETTINGS, MATCH_TIMEOUT_SECONDS
from .client import GenerationResult, Model
from .datasets import load_dataset
from .errors import ConfigurationError, InferenceError
from .inputs import positive_int


class ExperimentResult(GenerationResult):
    @property
    def metrics(self):
        return json.loads((self.output_dir/'metrics.json').read_text(encoding='utf-8'))

    @property
    def samples(self):
        return json.loads((self.output_dir/'samples.json').read_text(encoding='utf-8'))


def _batch_inputs(card, cases):
    values = dict(sample_ids=[case['id'] for case in cases], conditions=[case['conditions'] for case in cases],
                  candidate_counts=[case['num_samples'] for case in cases])
    if card['task'] == 'CSP':
        values['compositions'] = [case['composition'] for case in cases]
    elif card['inputs'].get('num_atoms'):
        for case in cases:
            if 'num_atoms' not in case:
                raise ConfigurationError(f"Dataset case {case['id']!r} requires num_atoms for {card['id']}")
        values['num_atoms'] = [case['num_atoms'] for case in cases]
    elif any('num_atoms' in case for case in cases):
        raise ConfigurationError(f"{card['id']} generates its own atom counts; remove num_atoms from the dataset")
    return values


def _compare(model, directory):
    worker = Path(__file__).with_name('_match.py')
    log = directory/'evaluation.log'
    try:
        with log.open('w', encoding='utf-8') as stream:
            process = subprocess.run([model.python, str(worker), str(directory)], cwd=directory,
                                     env=model._environment(gpu=None), stdout=subprocess.PIPE, stderr=stream,
                                     encoding='utf-8', check=True)
        return json.loads(process.stdout), None
    except (OSError, subprocess.CalledProcessError, ValueError) as exc:
        return {}, f'Reference matching failed: {exc}; see {log.name}'


def _statistics(dataset, attempts, comparisons, comparison_error, num_samples):
    groups = {case['id']: [] for case in dataset['cases']}
    counts = Counter()
    for attempt in attempts:
        status = attempt['status']
        counts[status] += 1
        item = {key: attempt[key] for key in ('attempt_id', 'candidate_id', 'status', 'cif_path') if key in attempt}
        groups[attempt['sample_id']].append(item)
    samples = []
    reference_count = 0
    match_counts = {budget: Counter() for budget in dict.fromkeys((1, num_samples))}
    best_distances = []
    errors = 0
    for case in dataset['cases']:
        candidates = sorted(groups[case['id']], key=lambda item: item['candidate_id'])
        row = dict(sample_id=case['id'], num_samples=case['num_samples'],
                   generated=sum(item['status'] == 'generated' for item in candidates),
                   reference='reference' in case, candidates=candidates)
        samples.append(row)
        if not row['reference']:
            continue
        reference_count += 1
        for candidate in candidates:
            status = candidate['status']
            if status == 'generated':
                comparison = comparisons.get(candidate['attempt_id'])
                if comparison is None:
                    comparison = dict(matched=None, normalized_rmsd=None, error=comparison_error)
                candidate.update(comparison)
                errors += candidate['matched'] is None
            else:
                unknown = status in ('planned', 'runtime_unknown')
                candidate.update(matched=None if unknown else False, normalized_rmsd=None)
        for budget, outcomes in match_counts.items():
            if row['num_samples'] < budget:
                continue
            outcomes['denominator'] += 1
            matches = [item['matched'] for item in candidates[:budget]]
            outcomes['hit'] += True in matches
            outcomes['unknown'] += True not in matches and (None in matches or len(matches) < budget)
        distances = [item['normalized_rmsd'] for item in candidates if item['normalized_rmsd'] is not None]
        if distances:
            best_distances.append(min(distances))
    total = sum(row['num_samples'] for row in samples)
    metrics = {'schema_version': 1, 'dataset': dataset['name'], 'task': dataset['task'], 'samples': len(samples),
               'num_samples': num_samples, 'planned_attempts': total, 'generated': counts['generated'],
               'generation_rate': counts['generated']/total, 'attempt_status_counts': dict(counts),
               'reference_samples': reference_count}
    if reference_count:
        rates = {}
        for budget, outcomes in match_counts.items():
            denominator = outcomes['denominator']
            if denominator:
                rates[str(budget)] = dict(matched=outcomes['hit'], unknown=outcomes['unknown'], denominator=denominator,
                                          lower=outcomes['hit']/denominator,
                                          upper=(outcomes['hit'] + outcomes['unknown'])/denominator)
        metrics.update(match_rate_at_k=rates,
                       mean_best_normalized_rmsd=mean(best_distances) if best_distances else None,
                       rmsd_reference_samples=len(best_distances), match_errors=errors,
                       matcher=dict(MATCHER_SETTINGS, timeout_seconds=MATCH_TIMEOUT_SECONDS))
    if comparison_error:
        metrics['evaluation_error'] = comparison_error
    return metrics, samples


def _report(model, dataset, directory, num_samples):
    result = ExperimentResult(directory)
    dataset_path = directory/'dataset.json'
    write_json(dataset_path, dataset)
    attempts = result.attempts
    refs = {case['id'] for case in dataset['cases'] if 'reference' in case}
    compare = any(row['status'] == 'generated' and row['sample_id'] in refs for row in attempts)
    comparisons, error = _compare(model, directory) if compare else ({}, None)
    metrics, samples = _statistics(dataset, attempts, comparisons, error, num_samples)
    request = json.loads((directory/'request.json').read_text(encoding='utf-8'))
    metrics.update(model=model.card['id'], dataset_sha256=sha256(dataset_path), generation_status=result.manifest['status'],
                   batch_size=request['batch_size'], seed=request['seed'])
    write_json(directory/'samples.json', samples)
    write_json(directory/'metrics.json', metrics)
    return result


def run(model, dataset, *, num_samples=1, batch_size=None, parameters=None, seed=0, gpu=None,
        output_dir=None, timeout=None, write_cifs=True, dry_run=False, download=False,
        model_path=None, source_path=None, data_path=None, python=None, cache_dir=None, extra_env=None):
    """Generate candidates per case, defaulting to the largest case budget or num_samples."""
    positive_int(num_samples, 'num_samples')
    handle = Model(model, model_path=model_path, source_path=source_path, data_path=data_path,
                   python=python, cache_dir=cache_dir, extra_env=extra_env)
    data = load_dataset(dataset, handle.card['task'])
    case_budgets = (case['num_samples'] for case in data['cases'] if 'num_samples' in case)
    default_num_samples = max(case_budgets, default=num_samples)
    for case in data['cases']:
        case.setdefault('num_samples', default_num_samples)
    json.dumps(data, allow_nan=False)
    values = _batch_inputs(handle.card, data['cases'])
    values.update(batch_size=batch_size, parameters=parameters, seed=seed, gpu=gpu, write_cifs=write_cifs)
    if dry_run:
        plan = handle.plan(**values)
        plan['dataset'] = {'name': data['name'], 'task': data['task'], 'samples': len(data['cases']),
                           'reference_samples': sum('reference' in case for case in data['cases'])}
        plan['num_samples'] = default_num_samples
        plan['sample_num_samples'] = {case['id']: case['num_samples'] for case in data['cases']}
        planned = sum(row['status'] == 'planned' for row in plan['attempts'])
        plan['planned_batches'] = (planned + plan['batch_size'] - 1)//plan['batch_size']
        return plan
    try:
        generation = handle.generate(output_dir=output_dir, timeout=timeout, download=download, **values)
    except InferenceError as exc:
        if exc.output_dir is not None:
            _report(handle, data, Path(exc.output_dir), default_num_samples)
        raise
    return _report(handle, data, generation.output_dir, default_num_samples)
