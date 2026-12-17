import os
import sys

COUNT = int(os.environ.get("IDT_COUNT", "1"))
SEED = int(os.environ.get("IDT_SEED", "0"))
import torch
import json
import ast
from pathlib import Path

sys.path[:0] = ["deps/plaid_peft", "deps/plaid", "deps/public_20261211"]
from pymatgen.core import Structure, Lattice, Composition, Element
from collections import Counter
from transformers import AutoModelForCausalLM, AutoTokenizer

mode, output = sys.argv[1:3]
check = output == "check"
torch.manual_seed(SEED)


def model():
    if mode == "mattergpt":
        sys.path.insert(0, "weights/mattergpt")
        from mattergpt_wrapper import MatterGPTWrapper, SimpleTokenizer

        return MatterGPTWrapper.from_pretrained("weights/mattergpt").eval(), SimpleTokenizer(
            "weights/mattergpt/Voc_prior"
        )
    from peft import PeftModel

    c = mode == "crystext"
    base = "weights/crystext/base/mistral-7b-v0.3-bnb-4bit" if c else "weights/llamat/" + mode
    adapter = "weights/crystext/CrysText" if c else base + "/adapter_ckpt"
    from transformers import PreTrainedTokenizerFast

    tok = (
        PreTrainedTokenizerFast(tokenizer_file=adapter + "/tokenizer.json", eos_token="</s>", bos_token="<s>")
        if c
        else AutoTokenizer.from_pretrained(base, local_files_only=True)
    )
    if check:
        return None, tok
    m = AutoModelForCausalLM.from_pretrained(
        base, torch_dtype=torch.bfloat16, device_map={"": 0}, local_files_only=True
    )
    size = max(len(tok), 128258 if mode == "llamat-3-cif" else 0)
    if not c and size > m.get_input_embeddings().num_embeddings:
        m.resize_token_embeddings(size,mean_resizing=False)
    return PeftModel.from_pretrained(m, adapter, is_trainable=False).eval(), tok


m, tok = model()
if check:
    print(mode, len(tok.vocab) if mode == "mattergpt" else tok.encode("Below is a description"))
    sys.exit()
out = Path(output)
out.mkdir()


def structure(raw, c):
    if c:
        return Structure.from_str(raw[raw.index("data_") :], fmt="cif")
    lines = raw.strip().splitlines()
    lattice = Lattice.from_parameters(*map(float, (lines[0] + " " + lines[1]).split()))
    sites = " ".join(lines[2:]).split()
    assert len(sites) % 4 == 0 and len(sites)
    return Structure(
        lattice, sites[::4], [list(map(float, sites[i + 1 : i + 4])) for i in range(0, len(sites), 4)]
    )


def generate():
    if mode == "mattergpt":
        m.cuda()
        for start in range(0, COUNT, 16):
            n = min(16, COUNT - start)
            y = m.generate(
                torch.full((n, 1), tok.stoi[">"], device="cuda"),
                prop=torch.tensor([[-1.0, 2.0]], device="cuda").repeat(n, 1),
                max_length=m.config.block_size,
                temperature=1.2,
                do_sample=True,
                top_k=0,
                top_p=0.9,
            )
            for s in y:
                yield dict(
                    raw=tok.decode(s.tolist()), eform=-1.0, bandgap=2.0, status="slices_pending_decode"
                )
        return
    from peft import PeftModel

    c = mode == "crystext"
    if c:
        sg = {"input": int(os.environ.get("IDT_SG", "1"))}
        cases = json.load(open("cases.json"))[:32]
        fmt = next(
            ast.literal_eval(a.value)
            for a in ast.parse(Path("extend16/CrysText/inference.py").read_text()).body
            if isinstance(a, ast.Assign) and getattr(a.targets[0], "id", "") == "alpaca_prompt"
        )
    else:
        cases = [{}]
    for case in cases:
        if c:
            num = case["atomic_numbers_input"]
            formula = Composition(Counter(Element.from_Z(z).symbol for z in num)).reduced_formula
            case["reference_space_group"] = sg[case["material_id"]]
            prompt = fmt.format(
                "Generate CIF for the given material description",
                f"Material composition is {formula}. It has a space group number {case['reference_space_group']}.",
                "",
            )
        else:
            prompt = "Below is a description of a bulk material. Generate a description of the lengths and angles of the lattice vectors and then the element type and coordinates for each atom within the lattice:\n"
        batch = tok(prompt, return_tensors="pt", return_token_type_ids=False).to("cuda")
        for start in range(0, COUNT, 4):
            y = m.generate(
                **batch,
                do_sample=True,
                num_return_sequences=min(4, COUNT - start),
                max_new_tokens=3000 if c else 500,
                pad_token_id=tok.eos_token_id,
                **({"temperature": 1.0} if c else {"temperature": 0.9, "top_p": 0.9}),
            )
            for j, raw in enumerate(
                tok.batch_decode(y[:, batch.input_ids.shape[1] :], skip_special_tokens=True)
            ):
                row = dict(case, raw=raw)
                if c:
                    row["candidate_id"] = start + j
                try:
                    s = structure(raw, c)
                    row.update(
                        atomic_numbers=list(map(int, s.atomic_numbers)),
                        frac_coords=s.frac_coords.tolist(),
                        lattice=s.lattice.matrix.tolist(),
                        status="generated"
                        if not c or Counter(s.atomic_numbers) == Counter(num)
                        else "composition_mismatch",
                    )
                except Exception as e:
                    row.update(status="invalid_structure", reason=str(e)[:250])
                yield row


with (
    torch.inference_mode(),
    (out / ("slices.jsonl" if mode == "mattergpt" else "attempts.jsonl")).open("x") as f,
):
    good = 0
    for i, r in enumerate(generate()):
        good += r["status"] == "generated"
        print(json.dumps(dict(r, attempt_index=i)), file=f, flush=True)
        if i == 31 and not good and mode != "mattergpt":
            raise RuntimeError("No valid structure in pilot")
