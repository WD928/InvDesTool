"""Evaluate CSP geometry in the selected interpreter with CUDA hidden."""
from collections import Counter
from contextlib import contextmanager
import json
import math
from pathlib import Path
import signal
import sys


MATCHER_SETTINGS = dict(ltol=0.3, stol=0.5, angle_tol=10, primitive_cell=True,
                        scale=True, attempt_supercell=False)
MATCH_TIMEOUT_SECONDS = 2


@contextmanager
def _deadline():
    def expired(*args):
        raise TimeoutError('Structure matching exceeded 2 seconds')

    previous = signal.signal(signal.SIGALRM, expired)
    signal.setitimer(signal.ITIMER_REAL, MATCH_TIMEOUT_SECONDS)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)


def _geometry(value, structure_type):
    return structure_type(value['lattice'], value['atomic_numbers'], value['frac_coords'])


def _reference(case, structure_type):
    value = case['reference']
    if 'cif' not in value:
        return _geometry(value, structure_type)
    structure = structure_type.from_str(value['cif'], fmt='cif', primitive=False)
    if not structure.is_ordered:
        raise ValueError('Reference CIF must describe an ordered crystal')
    counts = {str(number): count for number, count in Counter(structure.atomic_numbers).items()}
    if counts != case['composition']:
        raise ValueError('Reference CIF cell composition does not match the input')
    return structure_type(structure.lattice, structure.atomic_numbers, structure.frac_coords)


def compare(cases, attempts):
    from pymatgen.analysis.structure_matcher import StructureMatcher
    from pymatgen.core import Structure

    matcher = StructureMatcher(**MATCHER_SETTINGS)
    reference_cases = {case['id']: case for case in cases if 'reference' in case}
    references = {}
    errors = {}
    results = {}
    for attempt in attempts:
        sample_id = attempt['sample_id']
        if attempt['status'] != 'generated' or sample_id not in reference_cases:
            continue
        try:
            if sample_id not in references and sample_id not in errors:
                try:
                    references[sample_id] = _reference(reference_cases[sample_id], Structure)
                except Exception as exc:
                    errors[sample_id] = str(exc)
            if sample_id in errors:
                raise ValueError(errors[sample_id])
            with _deadline():
                distance = matcher.get_rms_dist(references[sample_id], _geometry(attempt, Structure))
            rmsd = float(distance[0]) if distance is not None else None
            if rmsd is not None and not math.isfinite(rmsd):
                raise ValueError('Structure matcher returned a nonfinite distance')
            value = {'matched': rmsd is not None, 'normalized_rmsd': rmsd}
        except Exception as exc:
            value = {'matched': None, 'normalized_rmsd': None, 'error': str(exc)}
        results[attempt['attempt_id']] = value
    return results


def main(output):
    dataset = json.loads((output/'dataset.json').read_text(encoding='utf-8'))
    attempts = json.loads((output/'attempts.json').read_text(encoding='utf-8'))
    print(json.dumps(compare(dataset['cases'], attempts), allow_nan=False))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
