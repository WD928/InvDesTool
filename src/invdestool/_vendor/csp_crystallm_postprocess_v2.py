"""Author-faithful CrystaLLM postprocessing; keep warnings without inventing CIF data."""
import importlib
import warnings

REVISION = 'crystallm-author-postprocess-v2-20261019'


def convert_crystallm_text(raw):
    from pymatgen.io.cif import CifParser
    util = importlib.import_module('crystallm._utils')
    cif = raw.split('\n\n')[0] + '\n'
    postprocess_error = None
    with warnings.catch_warnings(record=True) as recorded:
        warnings.simplefilter('always')
        # This try/except has the same scope as author bin/postprocess.py.
        # A helper failure retains the available text; CIF parsing, occupancies,
        # stoichiometry and nondegenerate geometry still have to pass normally.
        try:
            sg = util.extract_space_group_symbol(cif)
            if sg is not None and sg != 'P 1':
                cif = util.replace_symmetry_operators(cif, sg)
            cif = util.remove_atom_props_block(cif)
        except Exception as error:
            postprocess_error = {'error_type': type(error).__name__, 'error': str(error)}
        parser = CifParser.from_str(cif, frac_tolerance=0)
        parse = getattr(parser, 'parse_structures', None) or parser.get_structures
        structure = parse(primitive=False)[0]
    return structure, {'postprocess_revision': REVISION,
                       'author_postprocess_warning': postprocess_error,
                       'cif_parser_warnings': [str(w.message) for w in recorded] + list(parser.warnings)}
