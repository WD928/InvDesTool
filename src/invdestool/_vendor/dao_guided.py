"""DAO-G with the released DAO-P energy guider and strict checkpoint loading."""
from contextlib import contextmanager
from pathlib import Path


@contextmanager
def checkpoint_sigma(state):
    import torch
    from dao.pl_modules import diff_utils

    original = diff_utils.SigmaScheduler
    buffers = {key.split('.', 1)[1]: value for key, value in state.items() if key.startswith('sigma_scheduler.')}
    if set(buffers) != {'sigmas', 'sigmas_norm'}:
        raise ValueError('DAO checkpoint does not contain both sigma scheduler buffers')

    class SavedSigma(original):
        def __init__(self, timesteps, sigma_begin=0.01, sigma_end=1.0):
            torch.nn.Module.__init__(self)
            self.timesteps, self.sigma_begin, self.sigma_end = timesteps, sigma_begin, sigma_end
            for name, value in buffers.items():
                if len(value) != timesteps + 1:
                    raise ValueError(f'DAO sigma scheduler buffer {name} has the wrong length')
                self.register_buffer(name, value.clone())

    diff_utils.SigmaScheduler = SavedSigma
    try:
        yield
    finally:
        diff_utils.SigmaScheduler = original


def build(request):
    import hydra
    from omegaconf import OmegaConf
    import torch
    from dao.pl_modules.PTModels import CrystGenerativePretrainModel

    card = request['model']
    weights = Path(request['model_path'])
    generator_state = torch.load(weights / card['checkpoint'], map_location='cpu', weights_only=False)
    config = OmegaConf.load(weights / card['config'])
    config.model.pretrain_repr = None
    with checkpoint_sigma(generator_state['state_dict']):
        model = hydra.utils.instantiate(config.model, optim=config.optim, data=config.data,
                                        logging=config.logging, _recursive_=False)
    model.load_state_dict(generator_state['state_dict'], strict=True)
    guider_state = torch.load(weights / card['energy_checkpoint'], map_location='cpu', weights_only=False)
    with checkpoint_sigma(guider_state['state_dict']):
        energy = CrystGenerativePretrainModel(**guider_state['hyper_parameters'])
    energy.load_state_dict(guider_state['state_dict'], strict=True)
    if model.keep_coords or model.keep_lattice:
        raise ValueError('Guided DAO-G requires a composition-only generator')
    if (model.hparams.time_dim != energy.hparams.time_dim
            or model.beta_scheduler.timesteps != 1000 or energy.beta_scheduler.timesteps != 1000
            or not torch.equal(model.sigma_scheduler.sigmas, energy.sigma_scheduler.sigmas)
            or not torch.equal(model.beta_scheduler.sigmas, energy.beta_scheduler.sigmas)):
        raise ValueError('DAO-G and DAO-P have incompatible noise schedules or time dimensions')
    model.eval().requires_grad_(False).to('cuda:0')
    energy.eval().requires_grad_(False).to('cuda:0')
    times = torch.tensor([0, 1, 500, 1000], device='cuda:0')
    if not torch.equal(model.time_embedding(times), energy.time_embedding(times)):
        raise ValueError('DAO-G and DAO-P have incompatible time embeddings')
    return model, {'energy_model': energy}, ['Native DAO-P energy guidance with both saved sigma schedules']
