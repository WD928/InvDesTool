"""Environment sharing plans; never installs into a caller's Python."""
from importlib.resources import files
import json
import os
from pathlib import Path
import subprocess

from ._io import cache_root, write_json
from .download import file_lock
from .errors import ConfigurationError, DownloadError


def environment_plan():
    from .runtime_recipes import RECIPES, recipe
    plan = json.loads(files('invdestool').joinpath('data/environments.json').read_text())
    plan["extensions"] = {key: recipe(key) for key in RECIPES}
    from .runtime_recipes import groups
    plan["extension_groups"] = {name: item["models"][:] for name, item in groups().items()}
    return plan


def _runtime_path(profile, cache_dir):
    if profile not in {item['id'] for item in environment_plan()['profiles']}:
        raise ConfigurationError(f'Unknown runtime group {profile!r}; see invdestool envs')
    return cache_root(cache_dir)/'runtimes'/f'{profile}.json'


def configure_runtime(profile, *, python, cache_dir=None):
    """Save a shared interpreter for models assigned to this runtime group."""
    destination = _runtime_path(profile, cache_dir)
    interpreter = Path(python).expanduser().absolute()
    if not interpreter.is_file() or not os.access(interpreter, os.X_OK):
        raise ConfigurationError(f'Python is not executable: {interpreter}')
    result = {'profile': profile, 'python': str(interpreter)}
    write_json(destination, result)
    return result


def runtime_python(profile, cache_dir=None):
    if not profile:
        return None
    path = _runtime_path(profile, cache_dir)
    return json.loads(path.read_text())['python'] if path.is_file() else None


def dependency_plan(profile, python, cache_dir):
    recipe = next((item for item in environment_plan()['profiles'] if item['id'] == profile), None)
    if recipe is None:
        return None
    directory = cache_root(cache_dir)/'runtimes'/profile
    return {'profile': profile, 'python': python, 'python_version': recipe['python'],
            'platform': 'Linux x86_64', 'requirements': recipe['pip_requirements'],
            'requirements_file': str(directory/'requirements.txt'), 'wheelhouse': str(directory/'wheelhouse'),
            'setup_notes': recipe['setup_notes']}


def check_dependency_python(plan):
    if plan is None:
        raise ConfigurationError('This model has no shared runtime recipe')
    probe = "import platform, sys; print(platform.system(), platform.machine(), f'{sys.version_info.major}.{sys.version_info.minor}')"
    try:
        result = subprocess.run([plan['python'], '-c', probe], capture_output=True, text=True, timeout=10, check=True)
    except (OSError, subprocess.SubprocessError) as exc:
        raise ConfigurationError(f"Cannot inspect the selected runtime Python: {plan['python']}") from exc
    expected = f"{plan['platform']} {plan['python_version']}"
    if result.stdout.strip() != expected:
        raise ConfigurationError(f"Runtime wheel download requires {expected}; found {result.stdout.strip()}. "
                                 "Use --python or configure-runtime to choose a matching interpreter.")


def download_dependencies(plan):
    requirements = Path(plan['requirements_file'])
    wheelhouse = Path(plan['wheelhouse'])
    with file_lock(wheelhouse.parent/'.download.lock'):
        requirements.write_text('\n'.join(plan['requirements'])+'\n', encoding='utf-8')
        wheelhouse.mkdir(exist_ok=True)
        command = [plan['python'], '-m', 'pip', '--disable-pip-version-check', '--cache-dir',
                   str(wheelhouse.parent/'pip-cache'), 'download', '--only-binary=:all:',
                   '--dest', str(wheelhouse), '-r', str(requirements)]
        try:
            subprocess.run(command, capture_output=True, text=True, check=True)
        except subprocess.CalledProcessError as exc:
            raise DownloadError(f'Runtime wheel download failed; model files and downloaded wheels are kept.\n'
                                f'{exc.stderr.strip() or exc.stdout.strip()}') from exc
        except OSError as exc:
            raise DownloadError(f'Could not start pip for runtime wheel download: {exc}') from exc
    return {'profile': plan['profile'], 'requirements_file': str(requirements), 'wheelhouse': str(wheelhouse)}


def export_environments(destination):
    """Write recipes for new environments without running conda/pip or downloading."""
    destination = Path(destination).expanduser().absolute()
    destination.mkdir(parents=True, exist_ok=False)
    plan = environment_plan()
    write_json(destination/'plan.json', plan)
    for profile in plan['profiles']:
        name = profile['id']
        text = '# Candidate shared runtime; GPU smoke validation pending.\n'
        text += '\n'.join(profile['pip_requirements'])+'\n'
        (destination/f'{name}.requirements.txt').write_text(text)
        (destination/f'{name}.README.txt').write_text(profile['setup_notes']+'\n')
    for name, recipe in plan["extensions"].items():
        (destination / f"{name}.requirements.txt").write_text("\n".join(recipe["pip_requirements"]) + "\n")
        (destination / f"{name}.README.txt").write_text(recipe["status"] + "\n" + "\n".join(recipe["install"]) + "\n")
    from .runtime_recipes import groups
    for name, group in groups().items():
        flags = sorted({x for key in group["models"] for x in plan["extensions"][key]["pip_requirements"]
                        if x.startswith("--")})
        (destination / f"{name}.constraints.txt").write_text("\n".join(group["pins"]) + "\n")
        (destination / f"{name}.requirements.txt").write_text("\n".join(flags + group["pins"]) + "\n")
    return destination
