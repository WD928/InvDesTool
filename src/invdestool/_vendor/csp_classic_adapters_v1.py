"""Composition-only author samplers; checkpoint schedules are authoritative."""
import ast
import os
import sys
from pathlib import Path

ROOT = Path(".")  # Explicit paths are supplied by the private worker.


def paths(name):
    raise RuntimeError("Explicit model paths must be configured by the private worker")


def build(name, checkpoint_path, weights):
    import torch
    source, _, _, _ = paths(name)
    os.environ['PROJECT_ROOT'] = str(source)
    sys.path.insert(0, str(source))
    checkpoint = torch.load(checkpoint_path, map_location='cpu', weights_only=False)
    notes = []
    if name.startswith('crystalite'):
        from src.crystalite import CrystaliteModel
        from src.models.type_encoding_state import resolve_type_encoding
        # Use the exact author's constructor without importing its DNG/MLIP eval stack.
        tree = ast.parse((source / 'src/eval_crystalite_ckpt.py').read_text())
        fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef)
                  and n.name == '_build_model_from_ckpt')
        ns = dict(CrystaliteModel=CrystaliteModel, torch=torch, VZ=94, Any=object)
        exec(compile(ast.Module(body=[fn], type_ignores=[]), str(source / 'src/eval_crystalite_ckpt.py'), 'exec'), ns)
        model, cfg = ns['_build_model_from_ckpt'](ckpt=checkpoint, device=torch.device('cuda:0'))
        ema = checkpoint['ema_state_dict']
        names = {n for n, _ in model.named_parameters()}
        assert names == set(ema), 'Incomplete EMA parameters'
        with torch.no_grad():
            for n, p in model.named_parameters():
                assert p.shape == ema[n].shape
                p.copy_(ema[n].to(device=p.device, dtype=p.dtype))
        enc = resolve_type_encoding(checkpoint, vz=94)
        assert enc.name == 'atomic_number'
        notes.append('Exact author model constructor; complete EMA; no DNG or MLIP evaluator imported')
        return model, dict(cfg=cfg, encoding=enc), notes
    import hydra
    from omegaconf import OmegaConf
    cfg = OmegaConf.load(weights / 'hparams.yaml')
    if name.startswith('crysbfn'):
        import types
        # Author data_utils also contains an unrelated DNG evaluator with heavy
        # matminer/SMACT imports. Load its unchanged geometry utilities without
        # that isolated evaluator block; none of those names is used by sampling.
        module_name = 'crysbfn.common.data_utils'
        util_path = source / 'crysbfn/common/data_utils.py'
        util_tree = ast.parse(util_path.read_text())
        def unused_evaluator(node):
            if isinstance(node, ast.ImportFrom):
                return (node.module or '').startswith(('matminer.', 'crysbfn.evaluate.eval_utils'))
            if isinstance(node, ast.Assign):
                return any(isinstance(t, ast.Name) and t.id in ['CrystalNNFP', 'CompFP'] for t in node.targets)
            return isinstance(node, (ast.ClassDef, ast.FunctionDef)) and node.name in ['Crystal', 'vis_crystal']
        util_tree.body = [node for node in util_tree.body if not unused_evaluator(node)]
        util_module = types.ModuleType(module_name)
        util_module.__file__ = str(util_path)
        util_module.__package__ = 'crysbfn.common'
        sys.modules[module_name] = util_module
        exec(compile(util_tree, str(util_path), 'exec'), util_module.__dict__)
        cfg.model._target_ = 'crysbfn.pl_modules.crysbfn_csp_plmodel.CrysBFN_CSP_PL_Model'
        cfg.model.BFN._target_ = 'crysbfn.pl_modules.crysbfn_csp.CrysBFN_CSP'
        cfg.model.decoder._target_ = 'crysbfn.pl_modules.egnn.cspnet.CSPNet'
        notes.append('Author renamed cdvae/VM_BFN namespaces mapped to crysbfn/CrysBFN; original EMA state restored strictly; official ten-step entropy schedule')
        notes.append('Skipped isolated, unused DNG evaluator block in data_utils; unchanged geometry and sampler functions')
    elif name.startswith('dao'):
        # This is initialization from stage 2 for TRAINING, not inference conditioning.
        # The fine-tuned checkpoint below contains and strictly restores the whole model.
        cfg.model.pretrain_repr = None
        notes.append('Disabled training-only pretrain_repr path; strict complete fine-tuned state loaded')
    elif name.startswith('equicsp'):
        import equicsp.pl_modules.diff_utils as du
        buffers = {k.split('.', 1)[1]: v for k, v in checkpoint['state_dict'].items()
                   if k.startswith('sigma_scheduler.')}
        class CheckpointSigma(torch.nn.Module):
            def __init__(self, timesteps, sigma_begin, sigma_end):
                super().__init__()
                self.timesteps, self.sigma_begin, self.sigma_end = timesteps, sigma_begin, sigma_end
                for key, value in buffers.items():
                    self.register_buffer(key, value.clone())
        du.SigmaScheduler = CheckpointSigma
        notes.append('Restored all saved SigmaScheduler buffers, including legacy normalization buffers, directly from author checkpoint; no normalization recomputation')
    model = hydra.utils.instantiate(cfg.model, optim=cfg.optim, data=cfg.data,
                                   logging=cfg.logging, _recursive_=False)
    keys = model.load_state_dict(checkpoint if name.startswith('crysbfn') else checkpoint['state_dict'], strict=True)
    assert not keys.missing_keys and not keys.unexpected_keys
    assert not getattr(model, 'keep_coords', False) and not getattr(model, 'keep_lattice', False)
    model.eval().to('cuda:0')
    return model, {}, notes


def sample(name, model, runtime, batch, params, seed):
    if name.startswith('crysbfn'):
        import torch
        from crysbfn.common.data_utils import lattice_params_to_matrix_torch
        # Full connectivity is determined solely by atom count.
        edges = []
        offset = 0
        for n in batch.num_atoms.tolist():
            indices = torch.arange(n, device='cuda:0') + offset
            edges.append(torch.stack([indices.repeat_interleave(n), indices.repeat(n)]))
            offset += n
        batch.edge_index = torch.cat(edges, dim=1)
        output = model.sample(batch, **params)
        generated = dict(atom_types=output['atom_types'], num_atoms=output['num_atoms'],
                         frac_coords=output['frac_coords'],
                         lattices=lattice_params_to_matrix_torch(output['lengths'], output['angles']))
        return generated, output
    if not name.startswith('crystalite'):
        return model.sample(batch, **params)
    import torch
    from src.crystalite import mod1
    from src.crystalite.sampler import edm_sampler, clamp_lattice_latent
    from src.models.lattice_repr import lattice_latent_to_y1
    from pymatgen.core import Lattice
    cfg, enc = runtime['cfg'], runtime['encoding']
    nmax = max(int(cfg['nmax']), int(batch.num_atoms.max()))
    a0 = torch.zeros((batch.num_graphs, nmax), device='cuda:0', dtype=torch.long)
    mask = torch.arange(nmax, device='cuda:0')[None, :] >= batch.num_atoms[:, None]
    offset = 0
    for i, count in enumerate(batch.num_atoms.tolist()):
        a0[i, :count] = batch.atom_types[offset:offset+count]
        offset += count
    fixed = enc.encode_from_A0(a0=a0, pad_mask=mask)
    gen = torch.Generator(device='cuda:0').manual_seed(seed)
    lattice_repr = cfg.get('lattice_repr', 'ltri')
    samples = edm_sampler(model=model, pad_mask=mask, type_dim=enc.type_dim,
        sigma_min=float(cfg.get('sigma_min', .002)), sigma_max=float(cfg.get('sigma_max', 80)),
        sigma_data_type=float(cfg.get('sigma_data_type', 1)),
        sigma_data_coord=float(cfg.get('sigma_data_coord', .3)),
        sigma_data_lat=float(cfg.get('sigma_data_lattice', .3)),
        generator=gen, autocast_dtype=torch.bfloat16 if cfg.get('bf16', False) else None,
        fixed_atom_types=fixed, skip_type_scaling=True, lattice_repr=lattice_repr, **params)
    frac = mod1(samples['frac'] + .5).clamp(0., 1.)[~mask]
    latent = clamp_lattice_latent(samples['lat'].detach().cpu(), lattice_repr)
    y1 = clamp_lattice_latent(lattice_latent_to_y1(latent, lattice_repr=lattice_repr), 'y1')
    lengths = torch.exp(y1[:, :3]).numpy()
    angles = torch.rad2deg(torch.acos(y1[:, 3:].clamp(-1., 1.))).numpy()
    matrices = [Lattice.from_parameters(*lengths[i], *angles[i]).matrix for i in range(len(lengths))]
    import numpy as np
    return dict(atom_types=batch.atom_types, num_atoms=batch.num_atoms, frac_coords=frac,
                lattices=torch.as_tensor(np.asarray(matrices))), samples
