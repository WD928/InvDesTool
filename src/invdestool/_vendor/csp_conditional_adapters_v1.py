"""Four-dataset composition inputs for the two distinct conditional CDVAEs."""
import ast
import os
from pathlib import Path
import sys
import types

ROOT = Path(".")  # Explicit paths are supplied by the private worker.
NAMES=['cond_mp20','cond_mp60_calypso','con_default','con_full','con_less']


def settings(name):
    raise RuntimeError("Explicit model paths must be configured by the private worker")


def build(name,device='cpu'):
    import dotenv
    import hydra
    import torch
    from omegaconf import OmegaConf
    s=settings(name);source=s['source'];os.environ['PROJECT_ROOT']=str(source)
    sys.path.insert(0,str(source))
    # The archived author .env describes the author's machine, not this project.
    original_dotenv=dotenv.load_dotenv;dotenv.load_dotenv=lambda *a,**k:False
    try:
        if name.startswith('con_'):
            # PyXtal is used only by unrelated training-time symmetry preprocessing.
            package='concdvae.common.data_utils';path=source/'concdvae/common/data_utils.py'
            tree=ast.parse(path.read_text());tree.body=[n for n in tree.body if not (isinstance(n,ast.ImportFrom) and (n.module or '').startswith('pyxtal'))]
            module=types.ModuleType(package);module.__file__=str(path);module.__package__='concdvae.common';sys.modules[package]=module
            exec(compile(tree,str(path),'exec'),module.__dict__)
        c=OmegaConf.load(s['weights']/'hparams.yaml')
        model=hydra.utils.instantiate(c.model,optim=c.optim,data=c.data,logging=c.logging,_recursive_=False)
        raw=torch.load(s['checkpoint'],map_location='cpu',weights_only=False)
        keys=model.load_state_dict(raw['state_dict'],strict=True)
        assert not keys.missing_keys and not keys.unexpected_keys
        model.lattice_scaler=torch.load(s['weights']/'lattice_scaler.pt',map_location='cpu',weights_only=False)
        runtime=dict(spec=s,cfg=c,strict_main=True)
        if name.startswith('cond_'):
            model.prop_scalers=torch.load(s['weights']/'prop_scalers.pt',map_location='cpu',weights_only=False)
            scalers=dict(zip(c.data.prop,model.prop_scalers))
            scaler=scalers['pressure']
            runtime['pressure_GPa']=0.;runtime['normalized_pressure']=(0.-float(scaler.means.item()))/float(scaler.stds.item())
        else:
            import pandas as pd
            cp=OmegaConf.load(s['prior_hparams'])
            prior=hydra.utils.instantiate(cp.prior.prior_model,optim=cp.optim,data=cp.data,logging=cp.logging,_recursive_=False)
            state=torch.load(s['prior_checkpoint'],map_location='cpu',weights_only=False)['state_dict']
            # Same author loader: frozen training-only attached _model is supplied separately.
            state={k:v for k,v in state.items() if not k.startswith('_model.')}
            pk=prior.load_state_dict(state,strict=True);assert not pk.missing_keys and not pk.unexpected_keys
            prior.eval().to(device);prior.requires_grad_(False)
            properties=['crystal_system','spacegroup','formation_energy_per_atom','band_gap','e_above_hull','n_atom']
            reference=pd.read_csv(s['data_path']/'mp4conz/train.csv',usecols=properties)
            runtime.update(prior=prior,reference=reference,prior_cfg=cp,strict_prior=True,
                scope='Composition-clamped CSP adaptation; non-composition conditions drawn internally from the frozen author TRAIN prior, never test-reference properties.')
        model.eval().to(device);model.requires_grad_(False)
        return model,runtime
    finally:dotenv.load_dotenv=original_dotenv


def sample(name,model,runtime,attempts,seed,steps=100):
    import random
    from types import SimpleNamespace
    import numpy as np
    import torch
    from pymatgen.core import Lattice
    random.seed(seed);np.random.seed(seed);torch.manual_seed(seed)
    device=model.device;batch=len(attempts)
    numbers=[];counts=[]
    for a in attempts:
        z=[int(k) for k,n in sorted(a['counts'].items(),key=lambda x:int(x[0])) for _ in range(int(n))]
        numbers+=z;counts.append(len(z))
    atom_types=torch.tensor(numbers,dtype=torch.long,device=device);num_atoms=torch.tensor(counts,dtype=torch.long,device=device)
    ld=SimpleNamespace(n_step_each=steps,step_lr=1e-4,min_sigma=0.,save_traj=False,disable_bar=True,use_one=True)
    details=[]
    if name.startswith('cond_'):
        conditions={'composition':(atom_types,num_atoms),
                    'pressure':torch.full((batch,1),runtime['normalized_pressure'],device=device)}
        z=torch.randn(batch,model.hparams.latent_dim,device=device)
        latent=model.zgivenc(z,model.multiemb(conditions))
        samples=model.langevin_dynamics(latent,ld,num_atoms,atom_types)
        details=[dict(pressure_GPa=0.) for _ in attempts]
    else:
        prior=runtime['prior'];frame=runtime['reference'];rng=np.random.default_rng(seed)
        selected=rng.integers(0,len(frame),size=batch)
        names=[e.condition_name for e in prior.conditon_need]
        values={}
        if name=='con_full':
            for prop in names:
                values[prop]=frame.iloc[selected][prop].to_numpy().copy()
            # Count is part of the requested composition, not hidden target structure.
            values['n_atom']=np.array(counts)
        else:
            values['formation_energy_per_atom']=frame.iloc[selected]['formation_energy_per_atom'].to_numpy().copy()
            for prop in names:
                if prop not in values:
                    # Author less/use_one=True samples each missing condition from TRAIN.
                    idx=rng.integers(0,len(frame),size=batch)
                    values[prop]=frame.iloc[idx][prop].to_numpy().copy()
        context={k:torch.tensor(v,dtype=torch.float32,device=device) for k,v in values.items()}
        # The native method repeats one user context B times. These B independently
        # sampled contexts are its per-attempt vectorized equivalent, avoiding B^2.
        original=prior.condition_emb_box
        prior.condition_emb_box=types.MethodType(lambda self,inputs,randan_z,ld_kwargs=None:self.condition_model(inputs),prior)
        try:
            z=prior.gen(context,torch.randn(batch,model.hparams.latent_dim,device=device),ld)
        finally:prior.condition_emb_box=original
        embedding=model.condition_model({'formation_energy_per_atom':context['formation_energy_per_atom']})
        latent=model.z_condition(torch.cat((z,embedding),dim=1))
        samples=model.langevin_dynamics(latent,ld,gt_num_atoms=num_atoms,gt_atom_types=atom_types)
        details=[dict(author_train_row=int(i),internally_sampled_properties={k:float(v[j]) for k,v in values.items()}) for j,i in enumerate(selected)]
    output=[];offset=0
    for i,n in enumerate(counts):
        frac=samples['frac_coords'][offset:offset+n].detach().cpu().numpy()%1
        z=samples['atom_types'][offset:offset+n].detach().cpu().tolist();offset+=n
        lengths=samples['lengths'][i].detach().cpu().tolist();angles=samples['angles'][i].detach().cpu().tolist()
        row=dict(atomic_numbers=z,frac_coords=frac.tolist(),native_lengths=lengths,native_angles=angles,internal_conditions=details[i])
        try:
            lat=Lattice.from_parameters(*lengths,*angles).matrix
            row['lattice']=lat.tolist()
        except Exception as exc:
            row.update(status='conversion_failed',error_type=type(exc).__name__,error=str(exc))
        output.append(row)
    return output
