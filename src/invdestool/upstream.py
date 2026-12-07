"""Launch documented upstream model and workflow commands in their own runtimes."""
import json
import math
import os
from importlib.resources import files
from pathlib import Path
import re
import signal
import shutil
import subprocess
from urllib.parse import urlsplit

from ._io import inside, write_json
from .errors import ConfigurationError, InferenceError


def list_upstream():
    """Return the dated upstream catalog without network or accelerator access."""
    resource = files("invdestool").joinpath("data", "upstream.json")
    return json.loads(resource.read_text(encoding="utf-8"))


def upstream_info(name):
    """Return the command contract and assets for a catalog entry."""
    catalog = list_upstream()
    for entry in catalog["entries"]:
        if entry["id"] == name:
            return dict(entry, snapshot=catalog["snapshot"])
    raise ConfigurationError(f"Unknown upstream entry {name!r}; use invdestool upstream-list")


def run_upstream(name, *, source_path, python, output_dir, settings=None,
                 native_arguments=(), gpu=None, api_url=None, api_key_env=None,
                 timeout=None, dry_run=False):
    """Plan or launch an upstream command using an explicitly selected interpreter."""
    entry = upstream_info(name)
    source = Path(source_path).expanduser().absolute()
    interpreter = Path(python).expanduser().absolute()
    output = Path(output_dir).expanduser().absolute()
    options = dict(settings or {})
    fields = entry["settings"]
    unknown = options.keys() - fields.keys()
    if unknown:
        raise ConfigurationError(f"Unknown settings: {', '.join(sorted(unknown))}")
    missing = [
        key for key, field in fields.items()
        if key not in options and "default" not in field and field.get("required", True)
    ]
    if missing:
        raise ConfigurationError(f"Required settings: {', '.join(missing)}")
    values = {"output": str(output), "source": str(source)}
    missing_paths = []
    for key, field in fields.items():
        if key not in options and "default" not in field:
            continue
        value = str(options.get(key, field.get("default")))
        if not value.strip():
            raise ConfigurationError(f"{key} requires a value")
        if field.get("type") in ("file", "directory", "path", "executable"):
            path = Path(value).expanduser().absolute()
            ready = {"file": path.is_file, "directory": path.is_dir, "path": path.exists,
                     "executable": lambda: path.is_file() and os.access(path, os.X_OK)}
            if not ready[field["type"]]():
                missing_paths.append(str(path))
            value = str(path)
        if field.get("type") == "positive_int" and (not value.isdecimal() or int(value) < 1):
            raise ConfigurationError(f"{key} must be a positive integer")
        if field.get("type") == "nonnegative_int" and (not value.isdecimal() or int(value) >= 2**32):
            raise ConfigurationError(f"{key} must be an integer in 0..2**32-1")
        if field.get("type") == "number":
            try:
                finite = math.isfinite(float(value))
            except ValueError:
                finite = False
            if not finite:
                raise ConfigurationError(f"{key} must be a finite number")
        if "choices" in field and value not in field["choices"]:
            raise ConfigurationError(f"{key} must be one of {field['choices']}")
        values[key] = value
    if gpu is not None and not re.fullmatch(r"\d+|GPU-[\w-]+|MIG-[\w/-]+", str(gpu)):
        raise ConfigurationError("gpu must be a physical index or GPU/MIG UUID")
    if timeout is not None and (not math.isfinite(timeout) or timeout <= 0):
        raise ConfigurationError("timeout must be positive and finite")
    if isinstance(native_arguments, str) or any(not isinstance(x, str) for x in native_arguments):
        raise ConfigurationError("native_arguments must be a sequence of strings")

    environment = os.environ.copy()
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    environment["PYTHONUNBUFFERED"] = "1"
    environment["CUDA_DEVICE_ORDER"] = "PCI_BUS_ID"
    environment["CUDA_VISIBLE_DEVICES"] = "" if gpu is None else str(gpu)
    if api_url is not None or api_key_env is not None:
        if not entry.get("openai_environment"):
            raise ConfigurationError(f"{name} has no API environment settings")
    if entry.get("openai_environment"):
        key_env = api_key_env or "OPENAI_API_KEY"
        if api_key_env is None and not environment.get(key_env) and environment.get("CHATGPT_API_KEY"):
            key_env = "CHATGPT_API_KEY"
        if not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", key_env):
            raise ConfigurationError("Pass the environment variable name via api_key_env")
        if environment.get(key_env):
            environment["OPENAI_API_KEY"] = environment[key_env]
        elif not dry_run:
            raise ConfigurationError(f"Set {key_env} before starting {name}")
        if api_url is not None:
            endpoint = urlsplit(api_url)
            if (endpoint.scheme not in ("http", "https") or not endpoint.hostname
                    or endpoint.username is not None or endpoint.query or endpoint.fragment):
                raise ConfigurationError("Use an HTTP(S) API base URL without embedded credentials")
            environment["OPENAI_BASE_URL"] = api_url
    for key, value in entry.get("environment", {}).items():
        environment[key] = value.format_map(values)
    for key, field in fields.items():
        if key in values and "environment_variable" in field:
            environment[field["environment_variable"]] = values[key]

    work = inside(source, entry.get("cwd", "."))
    entrypoint = entry.get("required_file")
    required_path = inside(work, entrypoint) if entrypoint else work
    if not required_path.exists():
        missing_paths.append(str(required_path))
    if not interpreter.is_file() or not os.access(interpreter, os.X_OK):
        missing_paths.append(str(interpreter))
    execution_dir = output if entry.get("run_in_output") else work
    if execution_dir == output:
        search_path = environment.get("PYTHONPATH")
        environment["PYTHONPATH"] = os.pathsep.join([str(work), search_path] if search_path else [str(work)])
    stage_bundle = entry.get("stage_bundle")
    if stage_bundle:
        bundle_source = Path(values[stage_bundle])
        if output.resolve().is_relative_to(bundle_source.resolve()):
            raise ConfigurationError("Choose an output directory outside the upstream bundle")
        values[stage_bundle] = str(output / "bundle")
    command = [str(interpreter), *(arg.format_map(values) for arg in entry["command"])]
    for key, field in fields.items():
        if key in values:
            command.extend(arg.format_map(values) for arg in field.get("arguments", ()))
            if "hydra_override" in field:
                command.append(f'{field["hydra_override"]}={json.dumps(values[key], ensure_ascii=False)}')

    if name == "plaid-pp" and "qwen_dir" in values:
        execution_dir = Path(values["qwen_dir"])
        for folder in ("Qwen2.5-7b", "Qwen2.5-7b-tokenizer"):
            asset = execution_dir / "qwen-local" / folder
            if not asset.is_dir():
                missing_paths.append(str(asset))
        command[1] = str(required_path)
        command.remove("--online")

    if name == "invdesflow":
        bundle = Path(values["generator_bundle"])
        config = bundle / "hparams.yaml"
        megnet_config = Path(f'{values["megnet_model"]}.json')
        missing_paths.extend(str(path) for path in (config, megnet_config) if not path.is_file())
        if bundle.is_dir() and not any(path.is_file() for path in bundle.glob("*.ckpt")):
            missing_paths.append(str(bundle / "*.ckpt"))

    if entry.get("internal_script"):
        command[1] = str(Path(__file__).with_name(entry["internal_script"]))
    command.extend(native_arguments)
    plan = dict(entry=name, reference_revision=entry["revision"], source_path=str(source), cwd=str(execution_dir), output_dir=str(output),
                gpu=str(gpu) if gpu is not None else None, argv=command, missing_paths=missing_paths)
    asset_paths = {
        key: values[key] for key, field in fields.items()
        if key in values and field.get("type") in ("file", "directory", "path", "executable")
    }
    if stage_bundle:
        plan["bundle_source"] = str(bundle_source)
        asset_paths[stage_bundle] = str(bundle_source)
    if asset_paths:
        plan["asset_paths"] = asset_paths
    if entry.get("openai_environment"):
        plan["api_key_env"] = key_env
        plan["custom_api_url"] = api_url is not None or bool(environment.get("OPENAI_BASE_URL"))
    if dry_run:
        return plan
    if missing_paths:
        raise ConfigurationError("Missing required paths: " + ", ".join(missing_paths))
    output.mkdir(parents=True, exist_ok=False)
    write_json(output / "request.json", plan)
    manifest = dict(entry=name, status="running", output_dir=str(output))
    write_json(output / "manifest.json", manifest)
    if stage_bundle:
        try:
            def copy_or_link(filename, destination):
                if Path(filename).suffix in (".ckpt", ".safetensors"):
                    Path(destination).symlink_to(Path(filename).resolve())
                else:
                    shutil.copy2(filename, destination)
            shutil.copytree(bundle_source, values[stage_bundle], copy_function=copy_or_link)
        except OSError as exc:
            manifest.update(status="setup_error", error_type=type(exc).__name__)
            write_json(output / "manifest.json", manifest)
            raise InferenceError(f"Could not stage the TFMat run directory in {output}", output) from exc
    with (output / "runtime.log").open("w", encoding="utf-8") as stream:
        process = None
        try:
            process = subprocess.Popen(command, cwd=execution_dir, env=environment, stdout=stream,
                                       stderr=subprocess.STDOUT, start_new_session=True)
            returncode = process.wait(timeout=timeout)
        except (OSError, subprocess.TimeoutExpired, KeyboardInterrupt) as exc:
            if process is not None and process.poll() is None:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait()
            manifest.update(status="interrupted", error_type=type(exc).__name__)
            write_json(output / "manifest.json", manifest)
            raise InferenceError(f"Upstream command interrupted. See {output / 'runtime.log'}", output) from exc
    manifest.update(status="completed" if returncode == 0 else "runtime_error", returncode=returncode)
    write_json(output / "manifest.json", manifest)
    if returncode:
        raise InferenceError(f"Upstream command exited with {returncode}. See {output / 'runtime.log'}", output)
    return manifest
