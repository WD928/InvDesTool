"""CrystalDiT MP20 adapter. The worker owns RNG, CUDA, and run bookkeeping."""
from pathlib import Path
import sys


def build(request):
    import torch

    card = request['model']
    checkpoint = Path(request['model_path']) / card['checkpoint']
    sys.path.insert(0, request['source_path'])
    import generate_crystals as author

    fixed = card['fixed_parameters']
    model, _ = author.load_model(str(checkpoint), fixed['max_atoms'], torch.device('cuda:0'),
                                 fixed['hidden_size'], fixed['depth'], fixed['num_heads'])
    return model, author, ['Native CrystalDiT MP20 generation and per-slot decoding']


def sample(model, author, count, fixed):
    import torch

    diffusion = author.CrystalGaussianDiffusion(timesteps=fixed['timesteps'], beta_schedule=fixed['beta_schedule'])
    lattice, atoms = diffusion.p_sample_loop(model, batch_size=count, max_atoms=fixed['max_atoms'],
                                             device=torch.device('cuda:0'), progress=False)
    lattice, atoms = lattice.detach().cpu(), atoms.detach().cpu()
    if tuple(lattice.shape) != (count, 3, 3) or tuple(atoms.shape) != (count, fixed['max_atoms'], 5):
        raise RuntimeError('Unexpected native CrystalDiT batch shape')
    rows = []
    for slot in range(count):
        try:
            structures = author.convert_to_structure(lattice[slot:slot+1], atoms[slot:slot+1],
                                                     max_length=fixed['max_length'],
                                                     filter_rare_gases=fixed['filter_rare_gases'])
            if len(structures) != 1:
                raise ValueError('Native decoder did not return a structure for this slot')
            structure = structures[0]
            rows.append(dict(atomic_numbers=[int(site.specie.Z) for site in structure],
                             frac_coords=structure.frac_coords.tolist(), lattice=structure.lattice.matrix.tolist(),
                             num_atoms=len(structure)))
        except Exception as exc:
            rows.append(dict(status='conversion_failed', error_type=type(exc).__name__, error=str(exc)))
    return rows, {'native_lattice_vectors': lattice, 'native_atom_features': atoms}
