"""Generate the model reference. Run with PYTHONPATH=src."""
import argparse
import json
from pathlib import Path

from invdestool import list_models
from invdestool.client import generation_example
from invdestool.download import asset_plan
from invdestool.environments import environment_plan

ROOT = Path(__file__).resolve().parents[1]
CACHE = Path('/INVDESTOOL_CACHE')


def model_section(card, profiles):
    model_id = card['id']
    yield from ['', '## '+model_id, '', f"{card['family']} · {card['task']}", '', '### 论文与作者', '']
    for paper in card['papers']:
        label = 'arXiv DOI' if paper['doi_type'] == 'preprint' else 'DOI'
        citation = f"{label} `{paper['doi']}`" if paper['doi'] else '论文集未列 DOI'
        authors = ', '.join(paper['authors'])
        yield f"- {paper['title']}。{authors}。{citation}。[查看论文]({paper['url']})"
    if not card['runnable']:
        yield from ['', '状态为调研候选，等待接入生成适配器。', '']
        yield from ('- '+note for note in card['notes'])
        return
    profile = profiles[card['environment_profile']]
    yield from ['', '### 环境与输入', '',
                f"训练数据为 **{card['training_dataset']}**。模型库相对路径为 `{card['bundle_subdir']}`。",
                f"建议使用候选环境 `{profile['id']}`（Python {profile['python']}）。默认批大小为 `{card['batch_size']}`。",
                '用 `invdestool envs --export ./runtime-recipes` 导出依赖骨架。可按环境组保存解释器，也可为本配置绑定已准备好的单独解释器。[环境配置](environments.md)', '']
    observed = card['reference_runtime']
    pins = ', '.join(f'`{package}=={version}`' for package, version in observed['packages'].items())
    yield from [f"原运行环境的核心版本为 Python `{observed['python']}`、{pins}。", '']
    if card['runtime_notes']:
        yield from ('- '+note for note in card['runtime_notes'])
        yield ''
    if card['task'] == 'CSP':
        yield '输入为精确整数组成。'
    elif card['inputs'].get('num_atoms'):
        yield '输入为每个结构的目标原子数和采样次数。'
    else:
        yield '输入为采样次数，组成与原子数由模型生成。'
    for key, label in [('required_conditions', '必需条件'), ('optional_conditions', '可选条件')]:
        conditions = card['inputs'][key]
        if conditions:
            units = card['inputs']['units']
            values = ', '.join(f'`{name}`（{units[name]}）' if name in units else f'`{name}`' for name in conditions)
            yield f'- {label}包括 {values}。'
            if 'n_atom' in conditions:
                yield '- `n_atom` 可从输入派生。'
    yield from ['', '### 采样参数', '']
    if card['parameters']:
        yield from ['| 参数 | 默认值 | 类型与约束 | 用途 |', '|---|---|---|---|']
        for name, rule in card['parameters'].items():
            bounds = ', '.join(f'{key}={json.dumps(rule[key])}' for key in ('minimum', 'exclusive_minimum', 'maximum', 'choices') if key in rule)
            typing = f"{rule['type']} `{bounds}`" if bounds else rule['type']
            yield f"| `{name}` | `{json.dumps(rule['default'])}` | {typing} | {rule['description']} |"
    else:
        yield '该配置使用原生采样设置，暂无可覆盖的采样参数。'
    if card['fixed_parameters']:
        yield ''
        yield '公开的固定参数为 '+', '.join(f'`{key}={json.dumps(value)}`' for key, value in card['fixed_parameters'].items())+'。'
    yield from ['', '### 文件与下载', '']
    source = card['source']
    model_root = CACHE/'models'/card['bundle_subdir']
    source_root = CACHE/'sources'/(card['family']+'-'+source.get('revision', 'local'))
    if card['manual_instructions']:
        yield card['manual_instructions']
        yield ''
    yield from ['| 内容 | 获取方式 | 下载文件或材料 | 默认落盘位置 |', '|---|---|---|---|']
    for action in asset_plan(card, model_root, source_root, source_root/'data'):
        mode = '可自动下载' if action['mode'] == 'automatic' else '手动准备'
        target = '$CACHE/'+str(Path(action['destination']).relative_to(CACHE))
        name = action['download_filename'] or ('作者源码目录' if action['kind'] == 'source' else action['path'])
        material = f"[`{name}`]({action['url']})" if action['url'] else f'`{name}`'
        if action.get('archive_member'):
            material += f"，包内 `{action['archive_member']}`"
        yield f"| {action['kind']} | {mode} | {material} | `{target}` |"
    if source.get('revision'):
        yield ''
        yield f"作者源码版本为 `{source['revision']}`。"
    if source.get('required_files'):
        yield ''
        yield '源码目录需要包含 '+', '.join(f'`{name}`' for name in source['required_files'])+'。'
    yield from ['', '```bash', f'invdestool info {model_id}', f'invdestool download {model_id} --dry-run', generation_example(card), '```', '']
    yield from ('- '+note for note in card['notes'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT/'docs/models.md')
    arguments = parser.parse_args()
    cards = list_models()
    profiles = {item['id']: item for item in environment_plan()['profiles']}
    lines = ['# InvDesTool模型手册', '',
             '安装后可用 `invdestool info MODEL` 查看任一配置，或用 `invdestool.model_info("MODEL")` 获取同一份结构化信息。',
             '这里的 `$CACHE` 依次取 `INVDESTOOL_CACHE`、`$XDG_CACHE_HOME/invdestool` 或 `~/.cache/invdestool`。`invdestool info` 显示本机解析出的实际路径。',
             '模型库按 `家族/训练数据/任务/配置 ID` 分层。可用 `invdestool configure-models-dir DIR` 保存整个模型库，或用 `invdestool configure MODEL --model-path DIR` 保存一个模型的目录。', '',
             '| 配置 ID | 家族 | 任务 | 适配状态 | 环境组 | 下载 |', '|---|---|---|---|---|---|---|']
    status = {'automatic': '可自动下载', 'partial_or_manual': '含手动步骤', 'not_integrated': '调研候选'}
    for card in cards:
        model_id = card['id']
        lines.append('| '+' | '.join([f'[{model_id}](#{model_id.lower()})', card['family'], card['task'],
                                      '已适配' if card['runnable'] else '候选',
                                      card.get('environment_profile', '待评估'), status[card['download_status']]])+' |')
    for card in cards:
        lines.extend(model_section(card, profiles))
    arguments.output.write_text('\n'.join(lines)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
