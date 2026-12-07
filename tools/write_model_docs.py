"""Generate the model reference. Run with PYTHONPATH=src."""
import argparse
import json
from pathlib import Path

from invdestool import list_models
from invdestool.client import generation_example
from invdestool.download import asset_plan
from invdestool.environments import environment_plan

ROOT = Path(__file__).resolve().parents[1]
CACHE = Path('/INVDESTOOL_CACHE')


def model_section(card, profiles):
    model_id = card['id']
    yield from ['', '## '+model_id, '', f"{card['family']} · {card['task']}", '', '### Papers and Authors', '']
    for paper in card['papers']:
        label = 'arXiv DOI' if paper['doi_type'] == 'preprint' else 'DOI'
        citation = f"{label} `{paper['doi']}`" if paper['doi'] else 'No DOI listed in the proceedings'
        authors = ', '.join(paper['authors'])
        yield f"- {paper['title']}. {authors}. {citation}. [Read the paper]({paper['url']})"
    if not card['runnable']:
        yield from ['', 'Research candidate awaiting a generation adapter.', '']
        yield from ('- '+note for note in card['notes'])
        return
    profile = profiles[card['environment_profile']]
    yield from ['', '### Environment and Inputs', '',
                f"Training dataset: **{card['training_dataset']}**. Relative path in the model library: `{card['bundle_subdir']}`.",
                f"Proposed environment: `{profile['id']}` (Python {profile['python']}). Default batch size: `{card['batch_size']}`.",
                'Run `invdestool envs --export ./runtime-recipes` to export the core dependencies. You can save a Python interpreter for the environment group or configure one for this model alone. [Environment setup](environments.md)', '']
    observed = card['reference_runtime']
    pins = ', '.join(f'`{package}=={version}`' for package, version in observed['packages'].items())
    yield from [f"Core versions from the original runtime: Python `{observed['python']}`, {pins}.", '']
    if card['runtime_notes']:
        yield from ('- '+note for note in card['runtime_notes'])
        yield ''
    if card['task'] == 'CSP':
        yield 'Supply an exact composition with integer element counts.'
    elif card['inputs'].get('num_atoms'):
        yield 'Supply the target atom count per structure and the number of sampling attempts.'
    else:
        yield 'Supply the number of sampling attempts. The model generates the composition and atom count.'
    for key, label in [('required_conditions', 'Required conditions'), ('optional_conditions', 'Optional conditions')]:
        conditions = card['inputs'][key]
        if conditions:
            units = card['inputs']['units']
            values = ', '.join(f'`{name}` ({units[name]})' if name in units else f'`{name}`' for name in conditions)
            yield f'- {label}: {values}.'
            if 'n_atom' in conditions:
                yield '- `n_atom` can be derived from the input.'
    yield from ['', '### Sampling Parameters', '']
    if card['parameters']:
        yield from ['| Parameter | Default | Type and constraints | Description |', '|---|---|---|---|']
        for name, rule in card['parameters'].items():
            bounds = ', '.join(f'{key}={json.dumps(rule[key])}' for key in ('minimum', 'exclusive_minimum', 'maximum', 'choices') if key in rule)
            typing = f"{rule['type']} `{bounds}`" if bounds else rule['type']
            yield f"| `{name}` | `{json.dumps(rule['default'])}` | {typing} | {rule['description']} |"
    else:
        yield 'This configuration uses the native sampling settings without overrides.'
    if card['fixed_parameters']:
        yield ''
        yield 'Fixed parameters: '+', '.join(f'`{key}={json.dumps(value)}`' for key, value in card['fixed_parameters'].items())+'.'
    yield from ['', '### Files and Downloads', '']
    source = card['source']
    model_root = CACHE/'models'/card['bundle_subdir']
    source_root = CACHE/'sources'/(card['family']+'-'+source.get('revision', 'local'))
    if card['manual_instructions']:
        yield card['manual_instructions']
        yield ''
    yield from ['| Asset | Download mode | File or resource | Default location |', '|---|---|---|---|']
    for action in asset_plan(card, model_root, source_root, source_root/'data'):
        mode = 'Automatic' if action['mode'] == 'automatic' else 'Manual'
        target = '$CACHE/'+str(Path(action['destination']).relative_to(CACHE))
        name = action['download_filename'] or ('Upstream source directory' if action['kind'] == 'source' else action['path'])
        material = f"[`{name}`]({action['url']})" if action['url'] else f'`{name}`'
        if action.get('archive_member'):
            material += f", archive member `{action['archive_member']}`"
        yield f"| {action['kind']} | {mode} | {material} | `{target}` |"
    if source.get('revision'):
        yield ''
        yield f"Upstream source revision: `{source['revision']}`."
    if source.get('required_files'):
        yield ''
        yield 'The source directory must contain '+', '.join(f'`{name}`' for name in source['required_files'])+'.'
    yield from ['', '```bash', f'invdestool info {model_id}', f'invdestool download {model_id} --dry-run', generation_example(card), '```', '']
    yield from ('- '+note for note in card['notes'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT/'docs/models.md')
    arguments = parser.parse_args()
    cards = list_models()
    profiles = {item['id']: item for item in environment_plan()['profiles']}
    lines = ['# InvDesTool Model Reference', '',
             'Run `invdestool info MODEL` to inspect a configuration, or call `invdestool.model_info("MODEL")` to get the same information as structured data.',
             '`$CACHE` is resolved in this order: `INVDESTOOL_CACHE`, `$XDG_CACHE_HOME/invdestool`, and `~/.cache/invdestool`. Run `invdestool info` to see the resolved paths.',
             'The model library uses `family/training_dataset/task/configuration_id`. Save the root with `invdestool configure-models-dir DIR`, or save a directory for one model with `invdestool configure MODEL --model-path DIR`.', '',
             '| Configuration ID | Family | Task | Adapter status | Environment group | Download mode |', '|---|---|---|---|---|---|---|']
    status = {'automatic': 'Automatic', 'partial_or_manual': 'Manual steps required', 'not_integrated': 'Research candidate'}
    for card in cards:
        model_id = card['id']
        lines.append('| '+' | '.join([f'[{model_id}](#{model_id.lower()})', card['family'], card['task'],
                                      'Integrated' if card['runnable'] else 'Candidate',
                                      card.get('environment_profile', 'Pending'), status[card['download_status']]])+' |')
    for card in cards:
        lines.extend(model_section(card, profiles))
    arguments.output.write_text('\n'.join(lines)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
