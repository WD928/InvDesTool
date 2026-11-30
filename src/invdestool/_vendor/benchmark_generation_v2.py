"""Versioned raw generation for corrected CSP conditions and queued DNG.

Legacy numerical implementations are imported read-only. Every requested
attempt is retained; failures are never replaced by extra samples.
"""
import argparse
from collections import Counter
import hashlib
import json
import math
import os
from pathlib import Path
import time

ROOT = Path(".")  # Explicit paths are supplied by the private worker.
BASE = None  # Supplied by the private worker.


def save(path,value):
    def clean(x):
        if isinstance(x,float) and not math.isfinite(x):return None
        if isinstance(x,dict):return {str(k):clean(v) for k,v in x.items()}
        if isinstance(x,(list,tuple)):return [clean(v) for v in x]
        return x
    tmp=path.with_name(path.name+f".{os.getpid()}.tmp");tmp.write_text(json.dumps(clean(value),allow_nan=False));tmp.replace(path)


def con_sample(model,runtime,jobs,params,seed,dng=False):
    """Native conditional prior plus native decoder; no reference encoder."""
    import random,types
    import numpy as np
    import torch
    from types import SimpleNamespace
    from pymatgen.core import Lattice
    random.seed(seed);np.random.seed(seed);torch.manual_seed(seed)
    ld=SimpleNamespace(n_step_each=params['n_step_each'],step_lr=params['step_lr'],min_sigma=params['min_sigma'],save_traj=False,disable_bar=True,use_one=True)
    device=model.device;n=len(jobs);prior=runtime['prior'];strategy=params['strategy']
    needed=[e.condition_name for e in prior.conditon_need]
    values={};rng=np.random.default_rng(seed)
    for key in needed:
        supplied=[j.get('conditions',{}).get(key) for j in jobs]
        if all(v is not None for v in supplied):values[key]=np.asarray(supplied,dtype=float)
        elif strategy=='less' and key!='formation_energy_per_atom':
            # This is the native less strategy: optional omitted properties
            # come from the frozen author TRAIN prior, never target geometry.
            index=rng.integers(0,len(runtime['reference']),size=n)
            values[key]=runtime['reference'].iloc[index][key].to_numpy().copy()
        else:raise ValueError(f"Missing required condition {key}")
    context={k:torch.tensor(v,dtype=torch.float32,device=device) for k,v in values.items()}
    original=prior.condition_emb_box
    prior.condition_emb_box=types.MethodType(lambda self,inputs,randan_z,ld_kwargs=None:self.condition_model(inputs),prior)
    try:z=prior.gen(context,torch.randn(n,model.hparams.latent_dim,device=device),ld)
    finally:prior.condition_emb_box=original
    energy=torch.tensor([[j['conditions']['formation_energy_per_atom']] for j in jobs],device=device,dtype=torch.float32).reshape(n)
    embedding=model.condition_model({'formation_energy_per_atom':energy})
    latent=model.z_condition(torch.cat((z,embedding),dim=1))
    num_atoms=torch.tensor([j['num_atoms_input'] for j in jobs],device=device)
    if dng:atom_types=None
    else:atom_types=torch.tensor([int(z) for j in jobs for z,count in sorted(j['counts'].items(),key=lambda x:int(x[0])) for _ in range(int(count))],device=device)
    result=model.langevin_dynamics(latent,ld,gt_num_atoms=num_atoms,gt_atom_types=atom_types)
    rows=[];offset=0
    for i,natoms in enumerate(result['num_atoms'].tolist()):
        lengths=result['lengths'][i].detach().cpu().tolist();angles=result['angles'][i].detach().cpu().tolist()
        row={'atomic_numbers':result['atom_types'][offset:offset+natoms].detach().cpu().tolist(),
             'frac_coords':result['frac_coords'][offset:offset+natoms].detach().cpu().tolist(),
             'lattice':Lattice.from_parameters(*lengths,*angles).matrix.tolist(),
             'provided_conditions':jobs[i]['conditions'],
             'effective_prior_conditions':{k:float(v[i]) for k,v in values.items()}}
        offset+=natoms;rows.append(row)
    return rows


def build(spec):
    backend=spec['backend']
    if backend=='mattergen':
        import sys
        from hydra.utils import instantiate
        sys.path.insert(0,str(ROOT/spec['source']))
        from mattergen.generator import CrystalGenerator
        from mattergen.common.utils.data_classes import MatterGenCheckpointInfo
        overrides=["++lightning_module.diffusion_module.model.element_mask_func={_target_:'mattergen.denoiser.mask_disallowed_elements',_partial_:True}"]
        info=MatterGenCheckpointInfo(model_path=(ROOT/spec['checkpoint']).parents[1],load_epoch='last',config_overrides=overrides,strict_checkpoint_loading=True)
        generator=CrystalGenerator(checkpoint_info=info,batch_size=spec['batch_size'],num_batches=1,
            properties_to_condition_on={},diffusion_guidance_factor=0.,record_trajectories=False)
        model=generator.model;model.eval()
        cfg=generator.load_sampling_config(batch_size=spec['batch_size'],num_batches=1)
        sampler=instantiate(cfg.sampler_partial)(pl_module=model)
        return model,{'generator':generator,'sampler':sampler,'mode':'native empty-property unconditional generation'}
    if backend in ['crystalflow','diffcsp','chemeleon','omatg']:
        from dng_multimodel_generate_2026_10_20 import build as native_build
        return native_build(backend,spec)
    if backend=='diffcsp_carbon':
        import torch,hydra
        from omegaconf import OmegaConf
        import sys
        source=ROOT/spec['source'];sys.path.insert(0,str(source));os.environ['PROJECT_ROOT']=str(source)
        cfg=OmegaConf.load(ROOT/spec['config'])
        model=hydra.utils.instantiate(cfg.model,optim=cfg.optim,data=cfg.data,logging=cfg.logging,_recursive_=False)
        ck=torch.load(ROOT/spec['checkpoint'],map_location='cpu',weights_only=False)
        model.load_state_dict(ck['state_dict'],strict=True);model.eval().to('cuda:0')
        assert not model.keep_coords and not model.keep_lattice
        return model,{'strict_state':True,'fixed_element':'C','architecture':cfg.model._target_}
    if backend in ['con_conditions','cond_pressure']:
        from csp_conditional_adapters_v1 import build as native_build
        model,runtime=native_build(spec['native_model'],'cuda:0')
        model.encode=lambda *a,**k:(_ for _ in ()).throw(RuntimeError('Reference encoder forbidden'))
        return model,runtime
    if backend=='mat2seq_recovered':
        from mat2seq_recovered_v1 import load
        model,tok,details=load('cuda:0');return model,{'tokenizer':tok,'details':details}
    if backend=='chemeleon_csp_alex':
        import csp_extension_adapters_v1 as native
        original=native.settings
        override=original('chemeleon');override['checkpoint']=ROOT/spec['checkpoint']
        native.settings=lambda name:override if name=='chemeleon' else original(name)
        return native.build('chemeleon')
    raise ValueError(f"Unimplemented backend: {backend}")


def sample(spec,model,runtime,jobs,seed):
    import torch
    backend=spec['backend']
    if backend=='mattergen':
        import numpy as np
        from mattergen.common.data.dataset import NumAtomsCrystalDataset
        from mattergen.common.data.collate import collate
        dataset=NumAtomsCrystalDataset(num_atoms=np.asarray([j['num_atoms_input'] for j in jobs]))
        conditioning=collate([dataset[i] for i in range(len(jobs))]).to('cuda:0')
        assert (conditioning.atomic_numbers==-1).all() and torch.isnan(conditioning.pos).all() and torch.isnan(conditioning.cell).all()
        _,mean=runtime['sampler'].sample(conditioning,mask=None)
        rows=[]
        for g in mean.to_data_list():
            cell=g.cell.detach().cpu().reshape(3,3)
            rows.append({'atomic_numbers':g.atomic_numbers.detach().cpu().reshape(-1).tolist(),
                'frac_coords':g.pos.detach().cpu().reshape(-1,3).tolist(),'lattice':cell.tolist(),
                'property_condition_mode':'unconditional via native empty-property interface'})
        return rows
    if backend in ['crystalflow','diffcsp','chemeleon','omatg']:
        from dng_multimodel_generate_2026_10_20 import sample as native_sample
        return native_sample(backend,model,[j['num_atoms_input'] for j in jobs],spec['sampling_parameters'])
    if backend=='diffcsp_carbon':
        from torch_geometric.data import Batch,Data
        from dng_multimodel_generate_2026_10_20 import unpack
        batch=Batch.from_data_list([Data(num_atoms=torch.tensor([j['num_atoms_input']]),num_nodes=j['num_atoms_input'],atom_types=torch.full((j['num_atoms_input'],),6,dtype=torch.long)) for j in jobs]).to('cuda:0')
        generated,trajectory=model.sample(batch,**spec['sampling_parameters'])
        rows=unpack(generated['atom_types'].detach().cpu(),generated['frac_coords'].detach().cpu(),generated['lattices'].detach().cpu(),generated['num_atoms'].detach().cpu());del trajectory
        return rows
    if backend=='con_conditions':return con_sample(model,runtime,jobs,spec['sampling_parameters'],seed,dng=spec['task']=='DNG')
    if backend=='cond_pressure':
        from types import SimpleNamespace
        from pymatgen.core import Lattice
        cfg=runtime['cfg'];scaler=dict(zip(cfg.data.prop,model.prop_scalers))['pressure']
        numbers=[int(z) for j in jobs for z,n in sorted(j['counts'].items(),key=lambda x:int(x[0])) for _ in range(int(n))]
        atom_types=torch.tensor(numbers,device=model.device);counts=torch.tensor([j['num_atoms_input'] for j in jobs],device=model.device)
        physical=torch.tensor([[j['conditions']['pressure_GPa']] for j in jobs],dtype=torch.float32,device=model.device)
        pressure=(physical-float(scaler.means.item()))/float(scaler.stds.item())
        conditions={'composition':(atom_types,counts),'pressure':pressure}
        z=torch.randn(len(jobs),model.hparams.latent_dim,device=model.device)
        latent=model.zgivenc(z,model.multiemb(conditions));ld=SimpleNamespace(n_step_each=spec['sampling_parameters']['n_step_each'],step_lr=spec['sampling_parameters']['step_lr'],min_sigma=spec['sampling_parameters']['min_sigma'],save_traj=False,disable_bar=True,use_one=True)
        result=model.langevin_dynamics(latent,ld,counts,atom_types);rows=[];offset=0
        for i,n in enumerate(counts.tolist()):
            rows.append({'atomic_numbers':result['atom_types'][offset:offset+n].detach().cpu().tolist(),'frac_coords':result['frac_coords'][offset:offset+n].detach().cpu().tolist(),'lattice':Lattice.from_parameters(*result['lengths'][i].detach().cpu().tolist(),*result['angles'][i].detach().cpu().tolist()).matrix.tolist(),'provided_conditions':jobs[i]['conditions'],'normalized_pressure':float(pressure[i].item())});offset+=n
        return rows
    if backend=='mat2seq_recovered':
        from mat2seq_recovered_v1 import prompt_for,decode
        tok=runtime['tokenizer'];rows=[]
        start=0
        while start<len(jobs):
            end_group=start+1
            while end_group<len(jobs) and jobs[end_group]['counts']==jobs[start]['counts']:end_group+=1
            group=jobs[start:end_group];ids,prefix,_=prompt_for(group[0]['counts'],tok)
            x=torch.tensor([ids],device='cuda:0').repeat(len(group),1)
            with torch.autocast('cuda',dtype=torch.bfloat16):y,ends=model.generate(x,spec['sampling_parameters']['max_new_tokens'],temperature=spec['sampling_parameters']['temperature'],top_k=spec['sampling_parameters']['top_k'],num_gens=len(group))
            for slot,job in enumerate(group):
                end=int(ends[slot]);tokens=y[slot,:end if end>0 else y.size(1)].tolist();text=tok.decode(tokens)
                row={'native_text':text,'native_token_ids':tokens,'terminated':end>0}
                try:
                    _,info=decode(text,job['counts'],prefix);row.update(info)
                    if end<=0:row.update(status='conversion_failed',error='No normal termination')
                    elif not info['composition_preserved']:row.update(status='conversion_failed',error='Stoichiometry changed')
                except Exception as e:row.update(status='conversion_failed',error_type=type(e).__name__,error=str(e))
                rows.append(row)
            start=end_group
        return rows
    if backend=='chemeleon_csp_alex':
        from csp_extension_adapters_v1 import sample as native_sample
        selected=[]
        for j in jobs:
            z=[int(z) for z,n in sorted(j['counts'].items(),key=lambda x:int(x[0])) for _ in range(int(n))]
            selected.append(dict(j,atomic_numbers_input=z))
        return native_sample('chemeleon',model,runtime,selected,seed)[0]
    raise ValueError(backend)


