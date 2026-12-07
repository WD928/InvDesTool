import hashlib
import json
import os
from pathlib import Path
import tempfile


def sha256(path):
    return _file_digest(path, hashlib.sha256())


def md5(path):
    return _file_digest(path, hashlib.md5(usedforsecurity=False))


def _file_digest(path, digest):
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def write_json(path, value):
    """Atomic JSON commit; no global or caller-directory changes."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix="." + path.name, dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(value, stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def cache_root(path=None):
    if path is not None:
        return Path(path).expanduser().absolute()
    configured = os.environ.get("INVDESTOOL_CACHE")
    if configured:
        return Path(configured).expanduser().absolute()
    return Path(os.environ.get("XDG_CACHE_HOME", str(Path.home() / ".cache"))).expanduser().absolute() / "invdestool"


def inside(root, relative):
    root = Path(root).resolve()
    relative = Path(relative)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError(f"Expected a relative path inside {root}: {relative}")
    path = root / relative
    if not path.resolve().is_relative_to(root):
        raise ValueError(f"Path escapes {root}: {relative}")
    return path
