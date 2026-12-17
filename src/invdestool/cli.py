"""Command-line model discovery, provisioning, diagnostics and generation."""
import argparse
import json
from pathlib import Path
import sys

from . import __version__
from .catalog import list_models
from .client import Model, configure_models_dir, generation_example, model_info
from .environments import configure_runtime, environment_plan, export_environments
from .errors import InvDesToolError
from .experiment import run
from .upstream import list_upstream, run_upstream, upstream_info


def emit(value):
    print(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False))


def _paths(parser, *, pythonpath=False):
    parser.add_argument('--cache-dir', help='Cache root; default $INVDESTOOL_CACHE or $XDG_CACHE_HOME/invdestool')
    parser.add_argument('--model-path', help='Model bundle directory or checkpoint file')
    parser.add_argument('--source-path', help='Author source checkout directory')
    parser.add_argument('--data-path', help='Author data root, e.g. containing mp4conz/train.csv')
    parser.add_argument('--python', help='Interpreter in the model runtime environment')
    if pythonpath:
        parser.add_argument('--pythonpath', help='Optional extra dependency directory, passed only to the model subprocess')


def _model_paths(arguments):
    return {key: getattr(arguments, key) for key in ('cache_dir', 'model_path', 'source_path', 'data_path', 'python')}


def _sampling_options(arguments):
    parameters = {}
    for item in arguments.param:
        key, separator, text = item.partition('=')
        if not separator:
            raise ValueError('--param requires KEY=JSON_VALUE')
        parameters[key] = json.loads(text)
    return dict(num_samples=arguments.num_samples, parameters=parameters, batch_size=arguments.batch_size,
                seed=arguments.seed, gpu=arguments.gpu, write_cifs=not arguments.no_cifs)


def print_model_info(card):
    print(f"{card['id']}  |  {card['family']}  |  {card['task']}")
    print('Adapter:', 'implemented' if card['runnable'] else 'discovery only')
    for paper in card['papers']:
        doi_type = 'arXiv DOI' if paper['doi_type'] == 'preprint' else 'DOI'
        print('Paper:', paper['title'])
        print('  Authors:', ', '.join(paper['authors']))
        print(f"  {doi_type}: {paper['doi'] or 'not listed in the proceedings'}")
        print('  Link:', paper['url'])
    if card['runnable']:
        runtime = card['runtime']
        print('Training dataset:', card['training_dataset'])
        print('Inputs:', json.dumps(card['inputs'], ensure_ascii=False))
        print('Default batch size:', card['batch_size'])
        profile = runtime['profile']
        print(f"Runtime group: {profile['id']} (candidate recipe, Python {profile['python']})")
        print(f"  Interpreter: {runtime['python']} ({runtime['python_origin']})")
        print(f"  Save group interpreter: invdestool configure-runtime {profile['id']} --python /path/to/bin/python")
        print('  Export setup recipe: invdestool envs --export ./runtime-recipes')
        observed = card['reference_runtime']
        pins = ', '.join(f'{package}=={version}' for package, version in observed['packages'].items())
        print(f"  Observed reference stack: Python {observed['python']}, {pins}")
        for note in card['runtime_notes']:
            print('  '+note)
        print('Parameters:')
        for key, rule in card['parameters'].items():
            bounds = [f'{name}={json.dumps(rule[name])}' for name in ('minimum', 'exclusive_minimum', 'maximum', 'choices') if name in rule]
            print(f"  {key} = {json.dumps(rule['default'])} ({', '.join([rule['type'], *bounds])}) — {rule['description']}")
        if not card['parameters']:
            print('  No sampling overrides. The native sampler uses its saved configuration.')
        if card['fixed_parameters']:
            print('Fixed parameters:', json.dumps(card['fixed_parameters'], ensure_ascii=False))
        installation = card['installation']
        print('Model bundle:', installation['model_path'])
        print('Library subdirectory:', installation['bundle_subdir'])
        print(f"  Save a custom bundle: invdestool configure {card['id']} --model-path /path/to/bundle")
        if card['manual_instructions']:
            print('  '+card['manual_instructions'])
        for action in installation['files']:
            print(f"  {action['kind']} [{action['mode']}] {action['destination']}")
            if action.get('download_filename'):
                print('    Download filename:', action['download_filename'])
            if action.get('archive_member'):
                print('    Archive member:', action['archive_member'])
            if action.get('revision'):
                print('    Source revision:', action['revision'])
            for relative in action.get('required_files', []):
                print('    Required source file:', relative)
            if action.get('url'):
                print('    URL:', action['url'])
        print(f"Download preview: invdestool download {card['id']} --dry-run")
        if card['download_status'] == 'partial_or_manual':
            print(f"Fetch automatic files only: invdestool download {card['id']} --available-only")
        print('Example:', generation_example(card))
    for note in card['notes']:
        print(' -', note)


def parser():
    main = argparse.ArgumentParser(description='InvDesTool inverse materials design with CSP and DNG')
    main.add_argument('--version', action='version', version=f'InvDesTool {__version__}')
    commands = main.add_subparsers(dest='command', required=True)
    commands.add_parser('extensions', help='List local generation adapters')
    models = commands.add_parser('models', help='List model variants and integration status (offline)')
    models.add_argument('--task', choices=['CSP', 'DNG', 'csp', 'dng'])
    models.add_argument('--family')
    models.add_argument('--runnable', action='store_true')
    models.add_argument('--json', action='store_true')
    info = commands.add_parser('info', help='Show inputs, units, parameters, files and limitations')
    info.add_argument('model')
    info.add_argument('--json', action='store_true')
    _paths(info)
    runtime = commands.add_parser('configure-runtime', help='Save a Python interpreter for a shared model runtime')
    runtime.add_argument('profile')
    runtime.add_argument('--python', required=True)
    runtime.add_argument('--cache-dir')
    library = commands.add_parser('configure-models-dir', help='Save the root of the family/dataset/task/model library')
    library.add_argument('models_dir')
    library.add_argument('--cache-dir')
    for name in ('configure', 'doctor', 'download', 'generate', 'run'):
        command = commands.add_parser(name, help='Generate and evaluate a built-in or custom dataset' if name == 'run' else None)
        command.add_argument('model')
        _paths(command, pythonpath=True)
        if name == 'doctor':
            command.add_argument('--verify-hashes', action='store_true')
            command.add_argument('--runtime', action='store_true', help='Probe installed modules using selected Python; CPU only')
        if name == 'download':
            command.add_argument('--dry-run', action='store_true', help='Show URLs/files; do not write or download')
            command.add_argument('--available-only', action='store_true', help='Fetch available files and report remaining manual steps')
            command.add_argument('--with-deps', action='store_true', help='Also download shared runtime wheels without installing them')
            command.add_argument('--timeout', type=float, default=30)
        if name == 'generate':
            inputs = command.add_mutually_exclusive_group()
            inputs.add_argument('--formula', action='append', help='Exact integer composition; repeat for multiple inputs')
            inputs.add_argument('--num-atoms', type=int, help='DNG atom count for each generated structure')
            inputs.add_argument('--input', type=Path, help='JSON: compositions or num_atoms, optional conditions')
            command.add_argument('--conditions', type=json.loads, help='JSON dictionary of explicit conditions')
        if name == 'run':
            command.add_argument('dataset', help='invdestool-demo or the path to a dataset JSON file')
        if name in ('generate', 'run'):
            sample_help = ('Candidates per case when no case sets num_samples' if name == 'run'
                           else 'CSP candidates per composition or DNG attempt count')
            command.add_argument('--num-samples', type=int, default=1, help=sample_help)
            command.add_argument('--param', action='append', default=[], help='Native parameter KEY=JSON_VALUE; repeatable')
            command.add_argument('--batch-size', type=int)
            command.add_argument('--seed', type=int, default=0)
            command.add_argument('--gpu', help='Physical GPU index or GPU UUID')
            command.add_argument('--output', type=Path, required=name == 'generate', help='New output directory; existing directories are refused')
            command.add_argument('--timeout', type=float, help='Overall inference wall time in seconds')
            command.add_argument('--no-cifs', action='store_true')
            command.add_argument('--download', action='store_true', help='Explicitly download required assets before generation')
            command.add_argument('--dry-run', action='store_true', help='Print plan only: no writes, downloads or GPU activity')
    commands.add_parser('upstream-list', help='List additional model and workflow entries')
    native_info = commands.add_parser('upstream-info', help='Show upstream settings, source and asset links')
    native_info.add_argument('entry')
    native = commands.add_parser('upstream-run', help='Plan or run an upstream model or workflow')
    native.add_argument('entry')
    native.add_argument('--source-path', required=True)
    native.add_argument('--python', required=True)
    native.add_argument('--output', required=True, type=Path)
    native.add_argument('--set', action='append', default=[], metavar='NAME=VALUE')
    native.add_argument('--arg', action='append', default=[], help='Additional upstream token; use --arg=TOKEN')
    native.add_argument('--gpu')
    native.add_argument('--api-url', help='OpenAI-compatible base URL for supported upstream clients')
    native.add_argument('--api-key-env', help='Name of environment variable containing the API key')
    native.add_argument('--timeout', type=float)
    native.add_argument('--dry-run', action='store_true')
    envs = commands.add_parser('envs', help='Show shared environment plan and exact conflicts')
    envs.add_argument('--model', help='Print a single runtime recipe and installation commands')
    envs.add_argument('--export', type=Path, help='Write recipes to a NEW directory; does not install')
    return main


def main(argv=None):
    command_parser = parser()
    arguments = command_parser.parse_args(argv)
    try:
        name = arguments.command
        if name == "doctor":
            from .extensions import _MODELS
            if arguments.model in _MODELS:
                from .runtime_recipes import doctor_extension
                paths = _model_paths(arguments)
                paths.pop("cache_dir")
                result = doctor_extension(arguments.model, **paths, pythonpath=arguments.pythonpath,
                                          check_runtime=arguments.runtime, verify_hashes=arguments.verify_hashes)
                emit(result)
                return 0 if result["ready"] else 1
        if name == 'download':
            from .extensions import _MODELS, download_extension
            if arguments.model in _MODELS:
                emit(download_extension(arguments.model, model_path=arguments.model_path,
                                        data_path=arguments.data_path,dry_run=arguments.dry_run,
                                        timeout=arguments.timeout))
                return 0
        if name == 'extensions':
            from .extensions import list_extensions
            emit(list_extensions())
            return 0
        if name == 'upstream-list':
            emit(list_upstream())
            return 0
        if name == 'upstream-info':
            emit(upstream_info(arguments.entry))
            return 0
        if name == 'upstream-run':
            pairs = [item.partition('=') for item in arguments.set]
            if any(not key or not separator for key, separator, _ in pairs):
                raise ValueError('--set requires NAME=VALUE')
            settings = {key: value for key, _, value in pairs}
            if len(settings) != len(pairs):
                raise ValueError('Each --set setting may be supplied once')
            emit(run_upstream(arguments.entry, source_path=arguments.source_path, python=arguments.python,
                              output_dir=arguments.output, settings=settings, native_arguments=arguments.arg,
                              gpu=arguments.gpu, api_url=arguments.api_url, api_key_env=arguments.api_key_env,
                              timeout=arguments.timeout, dry_run=arguments.dry_run))
            return 0
        if name == 'models':
            rows = list_models(arguments.task, arguments.family, True if arguments.runnable else None)
            if arguments.json:
                emit(rows)
            else:
                print(f"{'MODEL':48} {'TASK':4} {'ADAPTER':17} DOWNLOAD")
                for row in rows:
                    print(f"{row['id']:48} {row['task']:4} {('implemented' if row['runnable'] else 'not integrated'):17} {row['download_status']}")
            return 0
        if name == 'info':
            card = model_info(arguments.model, **_model_paths(arguments))
            if arguments.json or card.get('integration'):
                emit(card)
            else:
                print_model_info(card)
            return 0
        if name == 'configure-runtime':
            emit(configure_runtime(arguments.profile, python=arguments.python, cache_dir=arguments.cache_dir))
            return 0
        if name == 'configure-models-dir':
            emit(configure_models_dir(arguments.models_dir, cache_dir=arguments.cache_dir))
            return 0
        if name == 'envs':
            if arguments.model:
                from .runtime_recipes import RECIPES, recipe
                if arguments.model in RECIPES:
                    emit(recipe(arguments.model))
                else:
                    profile = model_info(arguments.model)["runtime"]["profile"]
                    if not profile:
                        raise ValueError("No runtime recipe for this entry")
                    emit(profile)
            else:
                emit(environment_plan())
            if arguments.export:
                export_environments(arguments.export)
            return 0
        if name == 'run':
            result = run(arguments.model, arguments.dataset, output_dir=arguments.output, timeout=arguments.timeout,
                         dry_run=arguments.dry_run, download=arguments.download, **_sampling_options(arguments),
                         **_model_paths(arguments), extra_env={'PYTHONPATH': arguments.pythonpath} if arguments.pythonpath else None)
            emit(result if arguments.dry_run else dict(result.metrics, output_dir=str(result.output_dir)))
            return 0
        if name != 'generate':
            model = Model(arguments.model, **_model_paths(arguments),
                      extra_env={'PYTHONPATH': arguments.pythonpath} if arguments.pythonpath else None)
        if name == 'configure':
            emit(model.configure())
        elif name == 'doctor':
            result = model.doctor(verify_hashes=arguments.verify_hashes, check_runtime=arguments.runtime)
            emit(result)
            return 0 if result['ready'] else 1
        elif name == 'download':
            if arguments.dry_run:
                emit(model.download_plan())
            else:
                emit(model.download(timeout=arguments.timeout, available_only=arguments.available_only,
                                    with_deps=arguments.with_deps))
        elif name == 'generate':
            values = {}
            if arguments.input:
                values = json.loads(arguments.input.read_text())
                if not isinstance(values, dict) or set(values) - {'compositions', 'num_atoms', 'conditions'}:
                    raise ValueError('Input JSON must contain only compositions or num_atoms, and optional conditions')
            elif arguments.formula:
                values['compositions'] = arguments.formula
            else:
                values['num_atoms'] = arguments.num_atoms
            if arguments.conditions is not None:
                values['conditions'] = arguments.conditions
            values.update(_sampling_options(arguments))
            from .client import generate
            result = generate(arguments.model, **_model_paths(arguments),
                              extra_env={'PYTHONPATH':arguments.pythonpath} if arguments.pythonpath else None,
                              output_dir=arguments.output, timeout=arguments.timeout, dry_run=arguments.dry_run,
                                    download=arguments.download, **values)
            emit(result if arguments.dry_run else result.manifest)
        return 0
    except (InvDesToolError, ValueError, OSError) as exc:
        print(f'{command_parser.prog}: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
