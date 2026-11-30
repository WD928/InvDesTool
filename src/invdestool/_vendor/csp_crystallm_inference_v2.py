"""Make the author's fused attention obey eval mode, like its ordinary branch."""
REVISION = 'crystallm-eval-attention-v2-20261019'


def configure_eval_attention(model):
    assert not model.training, 'Inference-only correction'
    changes = []
    for name, module in model.named_modules():
        if type(module).__name__ != 'CausalSelfAttention':
            continue
        assert not module.training
        previous = float(module.dropout)
        module.dropout = 0.0
        changes.append({'module': name, 'configured_dropout': previous,
                        'eval_attention_dropout': 0.0})
    assert changes, 'Expected the author GPT attention modules'
    return {'inference_revision': REVISION, 'eval_attention': changes,
            'checkpoint_config_dropout_unchanged': float(model.config.dropout)}
