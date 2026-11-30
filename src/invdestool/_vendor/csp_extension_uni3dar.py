"""Native Uni-3DAR sampling with attempt IDs and unfiltered raw results."""
import ast
import importlib
from pathlib import Path
import sys
import types

ROOT = Path(".")  # Explicit paths are supplied by the private worker.


def install_attention_fallback():
    """Equivalent PyTorch attention for the optional FlashAttention functions."""
    import torch
    import torch.nn.functional as F
    flash=types.ModuleType('flash_attn');module=types.ModuleType('flash_attn.flash_attn_interface')
    def dense(q,k,v,dropout_p=0.,softmax_scale=None,causal=False,**kwargs):
        assert dropout_p==0.,'Inference only'
        nq,nk=q.shape[1],k.shape[1]
        mask=None
        if causal:
            mask=torch.arange(nk,device=q.device)[None,:]<=torch.arange(nq,device=q.device)[:,None]+nk-nq
        out=F.scaled_dot_product_attention(q.transpose(1,2),k.transpose(1,2),v.transpose(1,2),
            attn_mask=mask,dropout_p=0.,scale=softmax_scale)
        return out.transpose(1,2).contiguous()
    def varlen(q,k,v,cu_seqlens_q,cu_seqlens_k,max_seqlen_q,max_seqlen_k,dropout_p=0.,**kwargs):
        rows=[]
        for i in range(len(cu_seqlens_q)-1):
            a,b=int(cu_seqlens_q[i]),int(cu_seqlens_q[i+1]);c,d=int(cu_seqlens_k[i]),int(cu_seqlens_k[i+1])
            rows.append(dense(q[a:b][None],k[c:d][None],v[c:d][None],dropout_p=dropout_p,**kwargs)[0])
        return torch.cat(rows,dim=0)
    module.flash_attn_func=dense;module.flash_attn_varlen_func=varlen
    flash.flash_attn_interface=module;sys.modules['flash_attn']=flash;sys.modules[module.__name__]=module
    # Verify bottom-right causal alignment against explicit attention arithmetic.
    torch.manual_seed(42)
    q=torch.randn(2,3,2,4);k=torch.randn(2,5,2,4);v=torch.randn(2,5,2,4)
    mask=torch.arange(5)[None,:]<=torch.arange(3)[:,None]+2
    logits=(q.transpose(1,2)@k.transpose(1,2).transpose(-1,-2))/2.
    expected=(torch.softmax(logits.masked_fill(~mask,-float('inf')),dim=-1)@v.transpose(1,2)).transpose(1,2)
    assert torch.allclose(dense(q,k,v,causal=True),expected,atol=1e-6,rtol=1e-6)


def build(checkpoint):
    import torch
    install_attention_fallback()
    source=SOURCE
    sys.path.insert(0,str(source))
    import uni3dar
    from unicore import options,tasks
    parser=options.get_training_parser()
    cli=['unused_data','--task','uni3dar','--loss','ar','--arch','uni3dar_sampler',
        '--emb-dim','1024','--num-head','16','--layer','24','--recycle','1','--batch-size','20',
        '--seed','2','--data-type','crystal','--merge-level','8','--grid-len','.24','--xyz-resolution','.01',
        '--tree-temperature','.4','--atom-temperature','.3','--xyz-temperature','.3','--count-temperature','1.',
        '--rank-ratio','1.','--rank-by','atom+xyz','--atom-type-key','atom_type','--atom-pos-key','atom_pos',
        '--lattice-matrix-key','lattice_matrix','--allow-atoms','all','--head-dropout','.1',
        '--crystal-component','1','--crystal-component-sqrt','--crystal-component-noise','.1',
        '--max-num-atom','128','--finetune-from-model',str(checkpoint),'--num-samples','20','--bf16']
    args=options.parse_args_and_arch(parser,input_args=cli);args.model='uni3dar_sampler'
    for key, value in PARAMETERS.items():
        setattr(args, key, value)
    task=tasks.setup_task(args);model=task.build_model(args)
    ck=torch.load(checkpoint,map_location='cpu',weights_only=False)
    model.load_state_dict(ck['ema']['params'],strict=True)
    assert args.crystal_pxrd==0
    # Add identity bookkeeping only; each native sample retains its original row.
    sampler=importlib.import_module('uni3dar.models.uni3dar_sampler')
    native_cond=sampler.get_crystal_cond
    def conditional_batch(*args,**kwargs):
        result=native_cond(*args,**kwargs)
        if kwargs.get('bsz',1)==1:
            for key in list(result):
                if key.startswith('decoder_'):result[key]=result[key][None]
        return result
    sampler.get_crystal_cond=conditional_batch
    tree=ast.parse((source/'uni3dar/models/uni3dar_sampler.py').read_text())
    cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='Uni3DARSampler')
    pop=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=='pop_and_delete')
    class AddIdentity(ast.NodeTransformer):
        def visit_Call(self,node):
            self.generic_visit(node)
            if (isinstance(node.func,ast.Attribute) and node.func.attr=='append'
                and isinstance(node.func.value,ast.Name) and node.func.value.id=='finished_results'):
                node.args[0].elts.append(ast.parse("count_vars['original_sample_id'][i]",mode='eval').body)
            return node
    pop=AddIdentity().visit(pop);ast.fix_missing_locations(pop)
    namespace=sampler.__dict__.copy();exec(compile(ast.Module(body=[pop],type_ignores=[]),str(source/'uni3dar/models/uni3dar_sampler.py'),'exec'),namespace)
    model.pop_and_delete=types.MethodType(namespace['pop_and_delete'],model)
    gen=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=='generate')
    class InitializeIdentity(ast.NodeTransformer):
        def visit_Assign(self,node):
            self.generic_visit(node)
            if any(isinstance(t,ast.Name) and t.id=='count_vars' for t in node.targets):
                return [node,ast.parse("count_vars['original_sample_id']=torch.arange(batch_size,device=device)").body[0]]
            return node
    gen=InitializeIdentity().visit(gen);ast.fix_missing_locations(gen)
    namespace=sampler.__dict__.copy();namespace['results_from_predictions']=raw_results
    exec(compile(ast.Module(body=[gen],type_ignores=[]),str(source/'uni3dar/models/uni3dar_sampler.py'),'exec'),namespace)
    model.generate=types.MethodType(namespace['generate'],model)
    model.eval().to('cuda:0').bfloat16()
    return model,dict(notes=['Strict author EMA; formula counts only, PXRD disabled; exact native sampling plus original-attempt IDs; no oversampling/score ranking/drop-invalid; FlashAttention inference calls use numerically checked PyTorch SDPA'])


def raw_results(data_type,minimum_level,finished_results,rank_ratio,**kwargs):
    # Keep each native token/coordinate sequence and original identity; conversion
    # happens in our adapter without discarding malformed lattice candidates.
    assert data_type=='crystal' and rank_ratio==1.
    rows=[dict(sample_id=int(item[3]),decoder_feat=item[0].detach().cpu(),
               decoder_phy_pos=item[1].detach().cpu(),scores=item[2].detach().cpu()) for item in finished_results]
    return rows,[0. for _ in rows],[len(r['decoder_feat']) for r in rows]


def sample(model,chosen,seed):
    import torch,numpy as np
    from ase.data import chemical_symbols
    from uni3dar.data.atom_data import atom_list
    from uni3dar.data.crystal_data_utils import fit_parallelepiped_symmetric_right_hand
    from ase import Atoms
    output=[]
    start=0
    while start<len(chosen):
        end=start+1
        while end<len(chosen) and chosen[end]['atomic_numbers_input']==chosen[start]['atomic_numbers_input']:end+=1
        numbers=chosen[start]['atomic_numbers_input'];model.args.batch_size=end-start
        data={'atom_type':[chemical_symbols[z] for z in numbers]}
        rows,_=model.generate(data=data,atom_constraint=np.array(numbers)-1)
        byid={r['sample_id']:r for r in rows}
        for i in range(end-start):
            row=byid.get(i)
            if row is None:
                output.append(dict(status='conversion_failed',error_type='UnfinishedAttempt',error='Native generation did not return this attempt'))
                continue
            features=row['decoder_feat'];pos=row['decoder_phy_pos'];level=features[:,4]
            active=level==model.atom_level_index
            mask=active&(features[:,3]<len(atom_list));lattice_mask=active&(features[:,3]==model.atom_lattice_id)
            try:
                assert int(lattice_mask.sum())==8,'Expected 8 generated lattice points'
                origin,vectors=fit_parallelepiped_symmetric_right_hand(pos[lattice_mask,:3].numpy())
                cell=vectors-origin
                atoms=Atoms(symbols=[atom_list[int(z)] for z in features[mask,3]],
                            positions=pos[mask,:3].float().numpy()-origin,cell=cell,pbc=True)
                result=dict(atomic_numbers=atoms.numbers.tolist(),frac_coords=atoms.get_scaled_positions(wrap=False).tolist(),lattice=atoms.cell.array.tolist())
            except Exception as e:result=dict(status='conversion_failed',error_type=type(e).__name__,error=str(e))
            result.update(native_decoder_feat=features.tolist(),native_decoder_phy_pos=pos.float().tolist(),native_scores=row['scores'].float().tolist())
            output.append(result)
        start=end
    return output,dict(rank_ratio=1.,score_ranking=False,exact_attempt_count=True)
