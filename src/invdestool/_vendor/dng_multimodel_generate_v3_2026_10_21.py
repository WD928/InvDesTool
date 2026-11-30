"""Native DNG sampling on common N inputs; preserve every raw attempt."""
import argparse
import hashlib
import importlib
import json
import os
from pathlib import Path
import pickle
import random
import sys
import time
import types

ROOT = Path(".")  # Explicit paths are supplied by the private worker.
BASE = None  # Supplied by the private worker.


def save(path, value):
    temp = path.with_name(path.name + '.tmp')
    temp.write_text(json.dumps(value, allow_nan=True) + '\n')
    temp.replace(path)


def reset(seed):
    import numpy as np
    import torch
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


class RenamedChemeleon(pickle.Unpickler):
    def find_class(self, module, name):
        return super().find_class(module.replace('chemeleon_rl', 'chemeleon_dng'), name)


def build(name, spec):
    import torch
    source = ROOT / spec['source']
    sys.path.insert(0, str(source))
    os.environ['PROJECT_ROOT'] = str(source)
    path = ROOT / spec['checkpoint']
    if name in ['crystalflow', 'diffcsp']:
        import hydra
        from omegaconf import OmegaConf
        cfg = OmegaConf.load(ROOT / spec['config'])
        assert ('diffusion_w_type' if name == 'diffcsp' else 'flow.CSPFlow') in cfg.model._target_
        model = hydra.utils.instantiate(cfg.model, optim=cfg.optim, data=cfg.data,
                                        logging=cfg.logging, _recursive_=False)
        checkpoint = torch.load(path, map_location='cpu', weights_only=False)
        compatibility = {}
        if name == 'diffcsp':
            extras = set(checkpoint['state_dict']) - set(model.state_dict())
            expected = {'type_sigma_scheduler.sigmas', 'type_sigma_scheduler.sigmas_norm'}
            assert not extras or extras == expected, extras
            if extras:
                # Published checkpoint retains two old schedule buffers that
                # the released forward and sampler never reference. Preserve
                # them as inert buffers and still strictly restore every key.
                code = (source / 'diffcsp/pl_modules/diffusion_w_type.py').read_text()
                assert 'type_sigma_scheduler' not in code
                schedule = torch.nn.Module()
                for key in ['sigmas', 'sigmas_norm']:
                    value = checkpoint['state_dict']['type_sigma_scheduler.'+key]
                    schedule.register_buffer(key, torch.zeros_like(value))
                assert not list(schedule.parameters())
                model.add_module('type_sigma_scheduler', schedule)
                compatibility = {'unused_schedule_buffers_preserved': sorted(extras),
                                 'author_forward_and_sampler_do_not_reference_them': True}
        model.load_state_dict(checkpoint['state_dict'], strict=True)
        assert not model.keep_coords and not model.keep_lattice
        if name == 'crystalflow':
            assert model.pred_type and model.guide_threshold is None
            assert not model.symmetrize_anchor and not model.symmetrize_rotavg
        info = {'architecture': cfg.model._target_, 'strict_state': True,
                'reference_geometry_or_composition': False, 'compatibility': compatibility}
    elif name == 'chemeleon':
        pm = types.ModuleType('chemeleon_checkpoint_namespace')
        pm.Unpickler = RenamedChemeleon
        for attr in ['load', 'loads', 'dump', 'dumps']:
            setattr(pm, attr, getattr(pickle, attr))
        ck = torch.load(path, map_location='cpu', weights_only=False, pickle_module=pm)
        from chemeleon_dng.diffusion.diffusion_module import DiffusionModule
        model = DiffusionModule(**ck['hyper_parameters'])
        model.load_state_dict(ck['state_dict'], strict=True)
        assert model.model.task.name.lower() == 'dng'
        assert model.diffusion_atom_type is not None
        info = {'architecture': type(model).__name__, 'strict_state': True,
                'checkpoint_native_steps': model.num_timesteps, 'task': 'dng',
                'namespace_mapping_only': 'chemeleon_rl -> chemeleon_dng'}
    elif name == 'omatg':
        import yaml
        from omg.omg_lightning import OMGLightning
        cfg = yaml.safe_load((ROOT / spec['config']).read_text())
        cfg['model']['si']['init_args']['integration_time_steps'] = spec['sampling_parameters']['integration_time_steps']
        def instantiate(value):
            if isinstance(value, list):
                return [instantiate(v) for v in value]
            if isinstance(value, dict):
                if 'class_path' in value:
                    module, attr = value['class_path'].rsplit('.', 1)
                    return getattr(importlib.import_module(module), attr)(**{
                        k: instantiate(v) for k, v in value.get('init_args', {}).items()})
                return {k: instantiate(v) for k, v in value.items()}
            if isinstance(value, str) and value.startswith('omg.'):
                module, attr = value.rsplit('.', 1)
                return getattr(importlib.import_module(module), attr)()
            return value
        model = OMGLightning(**{k: instantiate(v) for k, v in cfg['model'].items()})
        ck = torch.load(path, map_location='cpu', weights_only=False)
        model.load_state_dict(ck['state_dict'], strict=True)
        assert type(model.sampler._species_distribution).__name__ == 'MaskSpeciesDistribution'
        expected_position_prior = cfg['model']['sampler']['init_args']['pos_distribution']['class_path'].rsplit('.', 1)[-1]
        assert expected_position_prior in ['UniformPositionDistribution', 'NormalPositionDistribution']
        assert type(model.sampler._pos_distribution).__name__ == expected_position_prior
        assert type(model.sampler._cell_distribution).__name__ == 'InformedLatticeDistribution'
        model.si._enable_progress_bar = False
        info = {'architecture': type(model).__name__, 'strict_state': True,
                'species_prior': 'MaskSpeciesDistribution', 'position_prior': expected_position_prior,
                'cell_prior': 'author MP20 InformedLatticeDistribution',
                'native_integration_time_points': cfg['model']['si']['init_args']['integration_time_steps']}
    else:
        raise ValueError(name)
    model.eval().to('cuda:0')
    assert not model.training
    return model, info


def sample(name, model, counts, params):
    import torch
    from torch_geometric.data import Batch, Data
    if name in ['crystalflow', 'diffcsp']:
        batch = Batch.from_data_list([Data(num_atoms=torch.tensor([n]), num_nodes=n) for n in counts]).to('cuda:0')
        assert 'atom_types' not in batch and 'frac_coords' not in batch and 'lattices' not in batch
        generated, trajectory = model.sample(batch, **params)
        raw = {k: v.detach().cpu() for k, v in generated.items()}
        numbers = raw['atom_types']
        if name == 'diffcsp':
            assert numbers.ndim == 2 and numbers.shape[1] == 100
            decoded = numbers.argmax(dim=-1) + 1
            # Exactly the native trajectory's own categorical decoding rule.
            assert torch.equal(decoded, trajectory['atom_types'][-1].detach().cpu())
        else:
            decoded = numbers
        del trajectory
        rows = unpack(decoded, raw['frac_coords'], raw['lattices'], raw['num_atoms'])
        if name == 'diffcsp':
            offset = 0
            for row, n in zip(rows, raw['num_atoms'].tolist()):
                row['native_atom_type_scores'] = numbers[offset:offset+n].tolist()
                offset += n
        return rows
    if name == 'chemeleon':
        trajectory = model.sample(task='dng', num_atoms=counts, atom_types=None,
                                  return_trajectory=True, step_lr=params['step_lr'], verbose=False)
        final = trajectory.container[0]
        rows = unpack(final.atom_types.detach().cpu(), final.frac_coords.detach().cpu(),
                      final.lattices.detach().cpu(), final.num_atoms.detach().cpu())
        del trajectory
        return rows
    if name == 'omatg':
        from omg.datamodule import OMGData, Structure
        items = []
        for n in counts:
            # Shape-only placeholders, overwritten by each of the three native
            # DNG priors. No material's atom types, lattice or coordinates.
            s = Structure(cell=torch.eye(3), atomic_numbers=torch.ones(n, dtype=torch.long),
                          pos=torch.zeros((n, 3)), pos_is_fractional=True)
            item = OMGData(s)
            item.num_nodes = n
            items.append(item)
        batch = Batch.from_data_list(items).to('cuda:0')
        prior = model.sampler.sample_p_0(batch).to('cuda:0')
        assert (prior.species == 0).all(), 'DNG prior must mask all input species'
        generated = model.si.integrate(prior, model.model, save_intermediate=False)
        return unpack(generated.species.detach().cpu(), generated.pos.detach().cpu(),
                      generated.cell.detach().cpu(), generated.n_atoms.detach().cpu())
    raise ValueError(name)


def unpack(numbers, coords, cell, counts):
    rows, offset = [], 0
    for i, n in enumerate(counts.tolist()):
        rows.append({'atomic_numbers': numbers[offset:offset+n].tolist(),
                     'frac_coords': coords[offset:offset+n].tolist(), 'lattice': cell[i].tolist()})
        offset += n
    assert offset == len(numbers)
    return rows


