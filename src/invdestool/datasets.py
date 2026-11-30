"""Read the experiment dataset format without importing a model runtime."""
from collections import Counter
from importlib.resources import files
import json
import math
from pathlib import Path

from .errors import ConfigurationError
from .inputs import composition, positive_int


def _vectors(value, count):
    return (isinstance(value, (list, tuple)) and len(value) == count
            and all(isinstance(row, (list, tuple)) and len(row) == 3
                    and all(type(item) in (float, int) and math.isfinite(item) for item in row)
                    for row in value))


def _reference(value, directory, counts):
    if isinstance(value, str):
        path = directory/Path(value).expanduser()
        if path.suffix.lower() != '.cif' or not path.is_file():
            raise ConfigurationError(f'Reference must be a readable CIF file: {path}')
        return {'cif': path.read_text(encoding='utf-8')}
    if not isinstance(value, dict) or set(value) != {'atomic_numbers', 'lattice', 'frac_coords'}:
        raise ConfigurationError('Reference must be a CIF path or a geometry with atomic_numbers, lattice and frac_coords')
    numbers = value['atomic_numbers']
    if (not isinstance(numbers, (list, tuple)) or not numbers
            or any(type(number) is not int or not 1 <= number <= 118 for number in numbers)
            or not _vectors(value['lattice'], 3) or not _vectors(value['frac_coords'], len(numbers))):
        raise ConfigurationError('Invalid reference geometry')
    if {str(number): count for number, count in Counter(numbers).items()} != counts:
        raise ConfigurationError('Reference cell composition must match the input composition; use the exact cell formula')
    return value


def load_dataset(dataset, task):
    """Resolve an installed name, JSON file or in-memory dataset."""
    directory = Path.cwd()
    default_name = 'custom'
    if dataset == 'invdestool-demo':
        default_name = dataset
        dataset = json.loads(files('invdestool').joinpath('data/invdestool-demo.json').read_text(encoding='utf-8'))
    elif isinstance(dataset, (str, Path)):
        path = Path(dataset).expanduser().absolute()
        directory, default_name = path.parent, path.stem
        dataset = json.loads(path.read_text(encoding='utf-8'))
    if isinstance(dataset, (list, tuple)):
        dataset = {'cases': dataset}
    if not isinstance(dataset, dict) or not isinstance(dataset.get('cases'), (list, tuple)) or not dataset['cases']:
        raise ConfigurationError('Dataset must contain a nonempty cases list')
    if dataset.get('schema_version', 1) != 1 or dataset.get('task', task) != task:
        raise ConfigurationError(f'Dataset must use schema_version 1 and task {task}')
    name = dataset.get('name', default_name)
    if not isinstance(name, str) or not name.strip():
        raise ConfigurationError('Dataset name must be a nonempty string')
    cases = []
    seen = set()
    for case in dataset['cases']:
        if not isinstance(case, dict):
            raise ConfigurationError('Each dataset case must be a dictionary')
        sample_id = case.get('id')
        if not isinstance(sample_id, str) or not sample_id.strip() or sample_id in seen:
            raise ConfigurationError('Dataset cases must have unique nonempty string IDs')
        seen.add(sample_id)
        try:
            allowed = {'id', 'conditions', 'num_samples'}
            allowed.update({'composition', 'reference'} if task == 'CSP' else {'num_atoms'})
            if case.keys() - allowed:
                raise ConfigurationError(f'Unknown input fields: {sorted(case.keys() - allowed)}')
            conditions = case.get('conditions', {})
            if not isinstance(conditions, dict):
                raise ConfigurationError('Conditions must be a dictionary')
            row = {'id': sample_id, 'conditions': conditions}
            if 'num_samples' in case:
                row['num_samples'] = positive_int(case['num_samples'], 'num_samples')
            if task == 'CSP':
                counts = composition(case.get('composition'))
                row['composition'] = counts
                if case.get('reference') is not None:
                    row['reference'] = _reference(case['reference'], directory, counts)
            elif 'num_atoms' in case:
                row['num_atoms'] = positive_int(case['num_atoms'], 'num_atoms')
        except (ValueError, OSError) as exc:
            raise ConfigurationError(f'Dataset case {sample_id!r}: {exc}') from exc
        cases.append(row)
    result = {'schema_version': 1, 'name': name, 'task': task, 'cases': cases}
    if 'provenance' in dataset:
        result['provenance'] = dataset['provenance']
    return result
