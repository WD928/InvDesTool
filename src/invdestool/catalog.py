from collections import Counter
from copy import deepcopy
from functools import lru_cache
from importlib.resources import files
import json
import re

from .errors import ConfigurationError


def _directory_name(label):
    return re.sub(r'[^a-z0-9]+', '-', label.lower()).strip('-')


@lru_cache(maxsize=1)
def _catalog():
    data = files('invdestool').joinpath('data')
    catalog = json.loads(data.joinpath('models.json').read_text(encoding='utf-8'))
    guides = json.loads(data.joinpath('model_guides.json').read_text(encoding='utf-8'))
    for card in catalog['models']:
        guide = guides['families'][card['family']]
        card['papers'] = guide['papers'] + (guide.get('related_csp_papers', []) if card['task'] == 'CSP' else [])
        card['runtime_notes'] = guide.get('runtime_notes', []) if card['runnable'] else []
        if card['runnable']:
            card['reference_runtime'] = guides['runtime_references'][guide['runtime_reference']]
        card['manual_instructions'] = guides['manual_instructions'].get(card['id'])
        if card['runnable']:
            dataset = guides['training_dataset_overrides'].get(card['id'], card['variant'])
            card['training_dataset'] = dataset
            card['bundle_subdir'] = '/'.join((_directory_name(card['family']), _directory_name(dataset),
                                              card['task'].lower(), card['id']))
            card['source'].update(guide.get('source', {}))
        weights = guide.get('manual_weights', {})
        release = guide.get('release_bundle', {})
        member_prefix = release.get('member_prefixes', {}).get(card['id'])
        for asset in card['files']:
            if guide.get('download_filename') and (asset.get('url') or asset.get('bundle')):
                asset['download_filename'] = guide['download_filename']
            if not asset.get('url') and not asset.get('bundle') and weights:
                asset['manual_url'] = weights['url']
                asset['download_filename'] = weights.get('archive_filename') or asset['path'].rsplit('/', 1)[-1]
            if member_prefix:
                asset['bundle'] = {key: release[key] for key in ('url', 'sha256', 'bytes')}
                asset['bundle']['member_suffix'] = member_prefix+'/'+asset['path']
        if card['runnable']:
            automatic = card['source'].get('archive_url') and all(
                asset.get('url') or asset.get('bundle') for asset in card['files'])
            data_available = {asset['path'] for asset in card.get('data_assets', []) if asset.get('url')}
            automatic = automatic and all(path.removeprefix('data/') in data_available for path in card.get('data_files', []))
            card['download_status'] = 'automatic' if automatic else 'partial_or_manual'
        for name, rule in card['parameters'].items():
            if rule.get('description') == 'Native sampler parameter; see the pinned author source.':
                rule['description'] = guides['parameter_descriptions'][name]
    direct_assets = [asset for card in catalog['models'] if card['runnable']
                     for asset in card['files'] + card.get('data_assets', [])
                     if asset.get('url') and asset.get('sha256')]
    counts = Counter(asset['sha256'] for asset in direct_assets)
    for asset in direct_assets:
        if counts[asset['sha256']] > 1:
            asset['shared_download'] = True
    return catalog


def list_models(task=None, family=None, runnable=None):
    """List model variants without importing any model or accessing the network."""
    if task is not None and task.upper() not in ("CSP", "DNG"):
        raise ConfigurationError("task must be CSP or DNG")
    return [deepcopy(m) for m in _catalog()["models"]
            if (task is None or m["task"] == task.upper())
            and (family is None or m["family"].casefold() == family.casefold())
            and (runnable is None or m["runnable"] == runnable)]


def get_model(model_id):
    """Return a model card including inputs, parameters, assets and limitations."""
    for model in _catalog()["models"]:
        if model_id == model["id"] or model_id in model.get("aliases", []):
            return deepcopy(model)
    raise ConfigurationError(f"Unknown model {model_id!r}; use list_models() or invdestool models")


def parameters(card, supplied=None):
    result = {key: rule["default"] for key, rule in card["parameters"].items()}
    for key, value in (supplied or {}).items():
        if key not in card["parameters"]:
            raise ConfigurationError(f"{card['id']}: unknown parameter {key!r}; available: {', '.join(result)}")
        rule = card["parameters"][key]
        kind = rule["type"]
        valid = {"integer": lambda: type(value) is int,
                 "number": lambda: type(value) in (float, int),
                 "boolean": lambda: type(value) is bool,
                 "string": lambda: isinstance(value, str),
                 "object": lambda: isinstance(value, dict),
                 "null": lambda: value is None}[kind]()
        if not valid:
            raise ConfigurationError(f"{key} must have type {kind}")
        if kind in ("integer", "number"):
            import math
            if not math.isfinite(value):
                raise ConfigurationError(f"{key} must be finite")
        if "minimum" in rule and value < rule["minimum"]:
            raise ConfigurationError(f"{key} must be >= {rule['minimum']}")
        if "exclusive_minimum" in rule and value <= rule["exclusive_minimum"]:
            raise ConfigurationError(f"{key} must be > {rule['exclusive_minimum']}")
        if "maximum" in rule and value > rule["maximum"]:
            raise ConfigurationError(f"{key} must be <= {rule['maximum']}")
        if "choices" in rule and value not in rule["choices"]:
            raise ConfigurationError(f"{key} must be one of {rule['choices']}")
        result[key] = value
    return result
