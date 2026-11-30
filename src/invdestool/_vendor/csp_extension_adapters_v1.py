"""Independent inference adapters for the eight additional model families."""
import ast
import copy
import importlib
import io
from pathlib import Path
import pickle
import re
import sys
import types

ROOT = Path(".")  # Explicit paths are supplied by the private worker.


def settings(name):
    raise RuntimeError("Explicit model paths must be configured by the private worker")


def formula(numbers):
    from collections import Counter
    from pymatgen.core import Element
    return ''.join(Element.from_Z(z).symbol+str(n) for z,n in sorted(Counter(numbers).items()))


def geometry(numbers,frac,lattice,**extra):
    import numpy as np
    return dict(atomic_numbers=[int(z) for z in numbers],frac_coords=np.asarray(frac).tolist(),
                lattice=np.asarray(lattice).tolist(),**extra)


class RenamedChemeleon(pickle.Unpickler):
    def find_class(self,module,name):
        return super().find_class(module.replace('chemeleon_rl','chemeleon_dng'),name)


def build(name):
    spec=settings(name);source=spec['source'];sys.path.insert(0,str(source))
    import torch
    params=spec['sampling_parameters'];notes=[]
    if name=='chemeleon':
        pm=types.ModuleType('chemeleon_checkpoint_namespace');pm.Unpickler=RenamedChemeleon
        for attr in ['load','loads','dump','dumps']:setattr(pm,attr,getattr(pickle,attr))
        ck=torch.load(spec['checkpoint'],map_location='cpu',weights_only=False,pickle_module=pm)
        from chemeleon_dng.diffusion.diffusion_module import DiffusionModule
        model=DiffusionModule(**ck['hyper_parameters'])
        model.load_state_dict(ck['state_dict'],strict=True)
        assert model.model.task.name.lower()=='csp' and model.diffusion_atom_type is None
        model.eval().to('cuda:0')
        return model,dict(notes=['Author renamed chemeleon_rl modules mapped to chemeleon_dng; strict full state; native fixed-atom trajectory sampler'])
    if name in ['crystallm','mat2seq']:
        package='crystallm' if name=='crystallm' else 'mat2seq'
        # Avoid importing unrelated validity/MCTS evaluators from crystallm.__init__.
        pkg=types.ModuleType(package);pkg.__path__=[str(source/package)];sys.modules[package]=pkg
        tokenmod=importlib.import_module(package+'._tokenizer');pkg.CIFTokenizer=tokenmod.CIFTokenizer
        modelmod=importlib.import_module(package+'._model')
        ck=torch.load(spec['checkpoint'],map_location='cpu',weights_only=False)
        model=modelmod.GPT(modelmod.GPTConfig(**ck['model_args']))
        state={k.removeprefix('_orig_mod.'):v for k,v in ck['model'].items()}
        model.load_state_dict(state,strict=True);model.eval().to('cuda:0')
        inference_details={}
        if name=='crystallm':
            from csp_crystallm_inference_v2 import configure_eval_attention
            inference_details=configure_eval_attention(model)
        tokenizer=tokenmod.CIFTokenizer()
        assert max(tokenizer.id_to_token)<ck['model_args']['vocab_size']
        missing=sorted(set(range(ck['model_args']['vocab_size']))-set(tokenizer.id_to_token))
        return model,dict(tokenizer=tokenizer,unmapped_output_token_ids=missing,
            inference_details=inference_details,
            inference_revision=inference_details.get('inference_revision'),
            postprocess_revision='crystallm-author-postprocess-v2-20261019' if name=='crystallm' else None,
            notes=['Strict complete model state; native tokenizer IDs retained; composition-only prompt; all raw strings retained',
                   'Native tokenizer has unmapped output IDs '+str(missing)+'; such attempts retain raw token IDs and are recorded as decode failures, without inventing a token mapping'])
    if name=='uflowcsp':
        ck=torch.load(spec['checkpoint'],map_location='cpu',weights_only=False)
        hp=ck['hyper_parameters']
        # Reuse the exact sampling/geometry methods without constructing the
        # author's train-time metrics, fingerprint evaluator, or relaxation stack.
        tree=ast.parse((source/'src/models/meanflow_raw_module.py').read_text())
        cls=next(x for x in tree.body if isinstance(x,ast.ClassDef) and x.name=='MeanFlowRawLitModule')
        methods=['generate_conditioned_samples','_parse_formula_to_atom_types',
                 '_resolve_sample_atom_state','_generated_batch_to_array_dicts']
        ns=dict(torch=torch,re=re)
        for node in cls.body:
            if isinstance(node,ast.FunctionDef) and node.name in methods:
                exec(compile(ast.Module(body=[node],type_ignores=[]),str(source/'src/models/meanflow_raw_module.py'),'exec'),ns)
        class InferenceModule(torch.nn.Module):
            @property
            def device(self):return next(self.parameters()).device
        for method in methods:setattr(InferenceModule,method,ns[method])
        model=InferenceModule();model.denoiser=hp['denoiser'];model.ema_denoiser=copy.deepcopy(model.denoiser)
        model.meanflow=hp['meanflow']
        assert type(model.meanflow).__name__=='MeanFlowTransport','Unexpected geometry transport'
        model.load_state_dict(ck['state_dict'],strict=True)
        author_main=ast.parse((source/'src/match_meanflow_raw_all_formulas.py').read_text())
        defaults=next(ast.literal_eval(n.value) for n in ast.walk(author_main)
            if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='_transport_compat_defaults' for t in n.targets))
        for key,value in defaults.items():vars(model.meanflow).setdefault(key,value)
        sampling=dict(hp['sampling']);sampling.update(num_sampling_steps=params['num_steps'],generate_atom_types=False,
            target_spacegroup=None,compute_novelty=False,relax_structures=False)
        model.hparams=types.SimpleNamespace(sampling=sampling)
        model._sampling_generates_atom_types=False;model._formula_order_by_en=bool(hp['conditioning'].get('formula_order_by_en',False))
        model.global_rank=0;model.eval().to('cuda:0')
        return model,dict(notes=['Strict denoiser+EMA state; exact author raw-geometry and sampling methods; null SG; no crystal-system enumeration, refinement, evaluator or relaxation'])
    if name=='gemsdiff':
        from src.utils.scaler import LatticeScaler
        from src.model.gemsnet import GemsNetDiffusion
        from src.utils.hparams import Hparams
        hp=Hparams();hp.from_json(str(spec['checkpoint'].parent/'hparams.json'))
        hp.diffusion_steps = params['diffusion_steps']
        model=GemsNetDiffusion(lattice_scaler=LatticeScaler(),features=hp.features,
            knn=hp.knn,num_blocks=hp.layers,diffusion_steps=hp.diffusion_steps,x_betas=hp.x_betas)
        ck=torch.load(spec['checkpoint'],map_location='cpu',weights_only=False)
        model.load_state_dict(ck,strict=True);model.eval().to('cuda:0')
        return model,dict(notes=['Official MP checkpoint, strict full state; native composition-only sampling; lattice predicted by the network, no reference lattice'])
    if name=='omatg':
        import yaml
        from omg.omg_lightning import OMGLightning
        cfg=yaml.safe_load((spec['checkpoint'].parent/'train.yaml').read_text())
        cfg['model']['si']['init_args']['integration_time_steps'] = params['integration_time_steps']
        def instantiate(value):
            if isinstance(value,list):return [instantiate(x) for x in value]
            if isinstance(value,dict):
                if 'class_path' in value:
                    module,attr=value['class_path'].rsplit('.',1)
                    cls=getattr(importlib.import_module(module),attr)
                    return cls(**{k:instantiate(v) for k,v in value.get('init_args',{}).items()})
                return {k:instantiate(v) for k,v in value.items()}
            # jsonargparse supports an import path string as a default-argument class.
            if isinstance(value,str) and value.startswith('omg.'):
                module,attr=value.rsplit('.',1);return getattr(importlib.import_module(module),attr)()
            return value
        kwargs={k:instantiate(v) for k,v in cfg['model'].items()}
        model=OMGLightning(**kwargs)
        ck=torch.load(spec['checkpoint'],map_location='cpu',weights_only=False)
        model.load_state_dict(ck['state_dict'],strict=True)
        model.si._enable_progress_bar=False;model.eval().to('cuda:0')
        return model,dict(notes=['Exact author train.yaml model objects recursively instantiated; strict full state; native 210-time-point integrator and MP20 prior; geometry placeholders carry no target information'])
    if name=='uni3dar':
        from csp_extension_uni3dar import build as build_uni3dar
        return build_uni3dar(spec['checkpoint'])
    if name=='crystalformer':
        import jax
        import jax.numpy as jnp
        from crystalformer.src.transformer import make_transformer
        from crystalformer.src.sample import make_sample_crystal
        from crystalformer.src.checkpoint import load_data
        assert jax.devices()[0].platform=='gpu','JAX GPU initialization required'
        init,transformer=make_transformer(jax.random.PRNGKey(42),5,16,4,21,256,16,8,32,256,256,119,28,.1,.1)
        ck=load_data(str(spec['checkpoint']));state=ck['params']
        assert jax.tree_util.tree_structure(init)==jax.tree_util.tree_structure(state)
        assert [x.shape for x in jax.tree_util.tree_leaves(init)]==[x.shape for x in jax.tree_util.tree_leaves(state)]
        sampler=make_sample_crystal(transformer,21,119,28,16,4,None,params['temperature'],params['top_p'],params['top_K_spacegroups'],None,jnp.ones(119,dtype=int))
        return state,dict(sampler=sampler,notes=['Author model-card architecture and complete parameter-tree shapes verified; native formula-conditioned sampling; generated SG/Wyckoff, no target symmetry; no optimizer or relaxation'])
    raise NotImplementedError(name)


def parse_mat2seq(text):
    """Author postprocess's generated-SG expansion, with no candidate filtering."""
    from pymatgen.core import Lattice,Structure
    from pymatgen.symmetry.groups import SpaceGroup
    import numpy as np
    lines=[s.strip() for s in text.strip().splitlines() if s.strip()]
    assert lines[0].startswith('formula ') and lines[1].startswith('space_group_symbol ')
    group=SpaceGroup(lines[1].split()[1])
    tokens=lines[2].split();lattice=Lattice.from_parameters(*[float(tokens[i]) for i in [2,4,6,8,10,12]])
    species=[];coords=[]
    for line in lines[3:]:
        parts=line.split()
        if len(parts)!=5:continue
        atom=parts[0];point=np.asarray([float(v) for v in parts[2:]])
        for op in group.symmetry_ops:
            p=op.operate(point)%1.
            # Same periodic fractional tolerance as the author's already_exists.
            duplicate=any(z==atom and np.linalg.norm(np.minimum(abs(q-p),1-abs(q-p)))<.01 for z,q in zip(species,coords))
            if not duplicate:species.append(atom);coords.append(p)
    return Structure(lattice,species,coords)


def sample(name,model,runtime,chosen,seed):
    import torch
    import numpy as np
    p=settings(name)['sampling_parameters']
    if name=='chemeleon':
        counts=[len(j['atomic_numbers_input']) for j in chosen]
        numbers=[z for j in chosen for z in j['atomic_numbers_input']]
        traj=model.sample(task='csp',num_atoms=counts,atom_types=numbers,
                          return_trajectory=True,step_lr=p['step_lr'],verbose=False)
        final=traj.container[0];offset=0;rows=[]
        for i,n in enumerate(counts):
            rows.append(geometry(final.atom_types[offset:offset+n].cpu().tolist(),
                final.frac_coords[offset:offset+n].cpu().numpy(),final.lattices[i].cpu().numpy()))
            offset+=n
        return rows,dict(num_steps=model.num_timesteps)
    if name=='uflowcsp':
        # Equal-composition batches are required by the native conditioned interface.
        rows=[]
        for start in range(len(chosen)):
            if start and chosen[start]['atomic_numbers_input']==chosen[start-1]['atomic_numbers_input']:continue
            end=start+1
            while end<len(chosen) and chosen[end]['atomic_numbers_input']==chosen[start]['atomic_numbers_input']:end+=1
            xs=model.generate_conditioned_samples(target_formula=formula(chosen[start]['atomic_numbers_input']),
                target_spacegroup=None,num_samples=end-start,batch_size=end-start,noise_scale=p['noise_scale'])
            assert len(xs)==end-start
            from pymatgen.core import Lattice
            rows.extend(geometry(x['atom_types'],x['frac_coords'],Lattice.from_parameters(*x['lengths'],*x['angles']).matrix) for x in xs)
        return rows,dict(num_steps=p['num_steps'])
    if name in ['crystallm','mat2seq']:
        tok=runtime['tokenizer'];rows=[]
        for start in range(len(chosen)):
            if start and chosen[start]['atomic_numbers_input']==chosen[start-1]['atomic_numbers_input']:continue
            end=start+1
            while end<len(chosen) and chosen[end]['atomic_numbers_input']==chosen[start]['atomic_numbers_input']:end+=1
            nums=chosen[start]['atomic_numbers_input']
            from pymatgen.core import Composition,Element
            comp=Composition({Element.from_Z(z):nums.count(z) for z in sorted(set(nums))})
            ordered=list(comp.formula.split())
            if name=='crystallm':
                prompt='data_'+comp.formula.replace(' ','')+'\n';tokens=tok.encode(tok.tokenize_cif(prompt))
            else:
                prompt='formula '+''.join(f'{symbol} {number}_int ' for symbol,number in
                    [re.fullmatch(r'([A-Z][a-z]*)([0-9]+)',entry).groups() for entry in ordered])+'\n'
                tokens=tok.encode(tok.prompt_tokenize(prompt))
            x=torch.tensor(tokens,device='cuda:0',dtype=torch.long)[None,:].repeat(end-start,1)
            with torch.no_grad(),torch.autocast('cuda',dtype=torch.bfloat16):
                if name=='mat2seq':
                    y,ends=model.generate(x,p['max_new_tokens'],temperature=p['temperature'],top_k=p['top_k'],num_gens=end-start)
                else:
                    # The author's CrystaLLM helper assumes batch size 1.
                    # Use the identical token rule for a batch, stopping each
                    # attempt at its own first double newline.
                    y=x;ends=torch.zeros(end-start,dtype=torch.long,device=x.device)
                    newline=tok.token_to_id['\n'];previous=None
                    for _ in range(p['max_new_tokens']):
                        logits,_=model(y[:,-model.config.block_size:])
                        logits=logits[:,-1,:]/p['temperature']
                        top=torch.topk(logits,min(p['top_k'],logits.shape[-1])).values[:,-1:]
                        logits=logits.masked_fill(logits<top,-float('inf'))
                        nxt=torch.multinomial(torch.softmax(logits,dim=-1),num_samples=1)
                        y=torch.cat([y,nxt],dim=1)
                        if previous is not None:
                            done=(previous==newline)&(nxt[:,0]==newline)&(ends==0)
                            ends[done]=y.shape[1]
                            if bool((ends>0).all()):break
                        previous=nxt[:,0]
            for i in range(end-start):
                ids=y[i].tolist();endpos=int(ends[i]) if ends is not None else 0
                raw=None
                try:
                    raw=tok.decode(ids[:endpos] if endpos>0 else ids)
                    if name=='crystallm':
                        from csp_crystallm_postprocess_v2 import convert_crystallm_text
                        structure,postprocess_details=convert_crystallm_text(raw)
                    else:
                        structure=parse_mat2seq(raw);postprocess_details={}
                    row=geometry(structure.atomic_numbers,structure.frac_coords,structure.lattice.matrix,native_text=raw,native_token_ids=ids,prompt=prompt,**postprocess_details)
                except Exception as e:row=dict(status='conversion_failed',error_type=type(e).__name__,error=str(e),native_text=raw,native_token_ids=ids,prompt=prompt)
                rows.append(row)
        return rows,dict(native_format='CIF' if name=='crystallm' else 'Mat2Seq invariant sequence')
    if name=='gemsdiff':
        counts=torch.tensor([len(j['atomic_numbers_input']) for j in chosen],device='cuda:0',dtype=torch.long)
        numbers=torch.tensor([z for j in chosen for z in j['atomic_numbers_input']],device='cuda:0',dtype=torch.long)
        cell,frac=model.sampling(numbers,counts,verbose=False)
        rows=[];offset=0
        for i,n in enumerate(counts.tolist()):
            rows.append(geometry(numbers[offset:offset+n].cpu().tolist(),frac[offset:offset+n].cpu().numpy(),cell[i].cpu().numpy()))
            offset+=n
        return rows,dict(num_steps=model.diffusion_steps)
    if name=='omatg':
        from omg.datamodule import Structure,OMGData
        from torch_geometric.data import Batch
        from omg.sampler.cell_distributions import InformedLatticeDistribution
        from omg.sampler.position_distributions import UniformPositionDistribution
        from omg.sampler.species_distributions import MirrorSpecies
        assert isinstance(model.sampler._cell_distribution,InformedLatticeDistribution)
        assert isinstance(model.sampler._pos_distribution,UniformPositionDistribution)
        assert isinstance(model.sampler._species_distribution,MirrorSpecies)
        items=[]
        for j in chosen:
            nums=torch.tensor(j['atomic_numbers_input'],dtype=torch.long)
            structure=Structure(cell=torch.eye(3),atomic_numbers=nums,pos=torch.zeros((len(nums),3)),pos_is_fractional=True)
            item=OMGData(structure);item.num_nodes=len(nums);items.append(item)
        batch=Batch.from_data_list(items).to('cuda:0')
        prior=model.sampler.sample_p_0(batch).to('cuda:0')
        generated=model.si.integrate(prior,model.model,save_intermediate=False)
        rows=[];offset=0
        for i,n in enumerate(generated.n_atoms.tolist()):
            rows.append(geometry(generated.species[offset:offset+n].cpu().tolist(),
                generated.pos[offset:offset+n].cpu().numpy(),generated.cell[i].cpu().numpy()))
            offset+=n
        return rows,dict(integration_time_steps=p['integration_time_steps'],prior='author MP20 training-fitted prior')
    if name=='uni3dar':
        from csp_extension_uni3dar import sample as sample_uni3dar
        return sample_uni3dar(model,chosen,seed)
    if name=='crystalformer':
        import jax
        from crystalformer.src.formula import formula_string_to_composition_vector
        from crystalformer.src.wyckoff import symops
        from pymatgen.core import Lattice,Structure
        result=[];start=0
        while start<len(chosen):
            end=start+1
            while end<len(chosen) and chosen[end]['atomic_numbers_input']==chosen[start]['atomic_numbers_input']:end+=1
            # Author training find_composition_vector normalizes by the GCD.
            # The model receives this derived subset of the provided integer counts.
            from collections import Counter
            from functools import reduce
            from math import gcd
            from pymatgen.core import Element
            counts=Counter(chosen[start]['atomic_numbers_input']);factor=reduce(gcd,counts.values())
            normalized=''.join(Element.from_Z(z).symbol+str(n//factor) for z,n in sorted(counts.items()))
            composition=formula_string_to_composition_vector(normalized)
            values=runtime['sampler'](jax.random.PRNGKey(seed+start),model,end-start,composition)
            G,XYZ,A,W,M,L=[np.asarray(v) for v in values]
            for i in range(end-start):
                raw=dict(native_spacegroup=int(G[i]),native_lattice_params=L[i].tolist(),
                    native_wyckoff=W[i].tolist(),native_atomic_numbers=A[i].tolist(),
                    native_multiplicities=M[i].tolist(),native_xyz=XYZ[i].tolist())
                try:
                    species=[];coords=[]
                    for a,w,m,x in zip(A[i],W[i],M[i],XYZ[i]):
                        if int(a)==0 or int(m)==0:continue
                        operations=np.asarray(symops[int(G[i])-1,int(w),:int(m)]).reshape(-1,3,4)
                        for operation in operations:
                            coords.append((operation[:,:3]@x+operation[:,3])%1.);species.append(int(a))
                    structure=Structure(Lattice.from_parameters(*L[i]),species,coords)
                    row=geometry(structure.atomic_numbers,structure.frac_coords,structure.lattice.matrix,**raw)
                except Exception as e:row=dict(status='conversion_failed',error_type=type(e).__name__,error=str(e),**raw)
                result.append(row)
            start=end
        return result,dict(spacegroup_source='native prediction from composition',optimizer=None)
    raise NotImplementedError(name)
