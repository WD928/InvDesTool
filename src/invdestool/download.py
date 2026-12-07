"""Explicit, locked, resumable downloads. No model deserialization."""
from contextlib import contextmanager
from http.client import HTTPException
import json
import os
from pathlib import Path
import re
import shutil
import stat
import tempfile
import tarfile
from urllib.error import HTTPError, URLError
from urllib.parse import unquote, urlparse
from urllib.request import Request, urlopen
import zipfile

from ._io import cache_root, inside, md5, sha256, write_json
from .errors import DownloadError


@contextmanager
def file_lock(path):
    # Linux/macOS: kernel-released locks survive neither process crashes nor reboots.
    import fcntl
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(stream, fcntl.LOCK_UN)


def _verify(path, asset):
    if not path.is_file() or (asset.get("bytes") is not None and path.stat().st_size != asset["bytes"]):
        return False
    if asset.get("sha256"):
        return sha256(path) == asset["sha256"]
    if asset.get("md5"):
        return md5(path) == asset["md5"]
    return True


def _response_sizes(response, offset, expected):
    length = response.headers.get('Content-Length')
    if length is not None and not (length.isascii() and length.isdecimal()):
        raise DownloadError('Invalid Content-Length in download response')
    length = int(length) if length is not None else None
    if response.status == 200:
        if expected is not None and length is not None and length != expected:
            raise DownloadError(f'Remote file size differs from the manifest ({length} vs {expected} bytes)')
        return 0, length, expected if expected is not None else length
    if response.status != 206:
        raise DownloadError(f'Unexpected HTTP status: {response.status}')
    match = re.fullmatch(r'bytes ([0-9]+)-([0-9]+)/([0-9]+|\*)', response.headers.get('Content-Range', ''))
    if not match:
        raise DownloadError('Invalid Content-Range in download response; partial file preserved')
    start, end = (int(value) for value in match.groups()[:2])
    total = int(match[3]) if match[3] != '*' else expected
    span = end - start + 1
    if (start != offset or span <= 0 or (length is not None and span != length)
            or total is None or end >= total or (expected is not None and total != expected)):
        raise DownloadError('Inconsistent Content-Range in download response; partial file preserved')
    return offset, span, total


def _publish(part, destination, metadata, identity, digest):
    write_json(destination.with_name(destination.name+'.receipt.json'),
               dict(identity, bytes=part.stat().st_size, actual_sha256=digest))
    os.replace(part, destination)
    metadata.unlink(missing_ok=True)


def _preserve_partial(part):
    bad = part.with_name(part.name+'.invalid')
    if bad.exists():
        descriptor, name = tempfile.mkstemp(prefix=bad.name+'.', dir=part.parent)
        os.close(descriptor)
        bad = Path(name)
    part.replace(bad)
    return bad


def _restore_short_legacy_partial(part, metadata, identity):
    legacy = part.with_name(part.name+'.invalid')
    if (identity['sha256'] and identity['bytes'] is not None and not part.exists()
            and not metadata.exists() and legacy.is_file() and 0 < legacy.stat().st_size < identity['bytes']):
        write_json(metadata, identity)
        legacy.replace(part)


def fetch_file(asset, destination, *, timeout=30, progress=None):
    """Download an immutable file, verify size/hash, then atomically publish it.

    Existing files are verified and reused, never overwritten on mismatch.
    Partial transfers are resumed only against the same manifest identity.
    """
    destination = Path(destination).absolute()
    url = asset.get("url")
    if not url or urlparse(url).scheme not in ("http", "https"):
        raise DownloadError(f"No HTTP(S) download URL for {asset.get('path', destination.name)}; supply local files")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with file_lock(destination.with_name(destination.name + ".lock")):
        if destination.exists():
            if not _verify(destination, asset):
                raise DownloadError(f"Existing file does not match the manifest; preserved: {destination}")
            if not asset.get('sha256'):
                receipt_path = destination.with_name(destination.name+'.receipt.json')
                receipt = json.loads(receipt_path.read_text()) if receipt_path.is_file() else {}
                if receipt.get('url') != url or receipt.get('actual_sha256') != sha256(destination):
                    raise DownloadError(f'Existing unpinned file has no matching verified receipt; preserved: {destination}')
            return destination
        part = destination.with_name(destination.name + ".part")
        metadata = destination.with_name(destination.name + ".part.json")
        identity = {k: asset.get(k) for k in ("url", "sha256", "bytes")}
        expected = identity['bytes']
        digest = identity['sha256']
        _restore_short_legacy_partial(part, metadata, identity)
        previous = json.loads(metadata.read_text()) if metadata.is_file() else {}
        offset = part.stat().st_size if part.is_file() else 0
        if part.is_file() and digest and (expected is None or offset == expected):
            if sha256(part) == digest:
                _publish(part, destination, metadata, identity, digest)
                return destination
            if expected is not None and previous == identity:
                saved = _preserve_partial(part)
                metadata.unlink(missing_ok=True)
                raise DownloadError(f'SHA256 mismatch for complete artifact; preserved: {saved}')
        same_artifact = previous == identity or (digest and previous.get('sha256') == digest
                                                   and previous.get('bytes') == expected)
        if part.exists() and not same_artifact:
            if not digest or previous.get('url') != url:
                raise DownloadError(f"Partial file belongs to a different download; preserved: {part}")
            _preserve_partial(part)
            offset = 0
        write_json(metadata, identity)
        if expected is not None and offset > expected:
            raise DownloadError(f"Partial file exceeds expected size; preserved: {part}")
        headers = {"User-Agent": "invdestool/0.1", "Accept-Encoding": "identity"}
        if offset:
            headers["Range"] = f"bytes={offset}-"
        try:
            try:
                response = urlopen(Request(url, headers=headers), timeout=timeout)
            except HTTPError as exc:
                if exc.code != 416 or not offset or expected is not None:
                    raise
                exc.close()
                headers.pop('Range')
                response = urlopen(Request(url, headers=headers), timeout=timeout)
                offset = 0
            with response:
                received, response_bytes, total = _response_sizes(response, offset, expected)
                start = received
                limit = start + response_bytes if response_bytes is not None else total
                if 'text/html' in response.headers.get('Content-Type', '').lower():
                    raise DownloadError("Received an HTML page instead of the requested artifact")
                with part.open('ab' if start else 'wb') as stream:
                    while True:
                        block = response.read1(1024*1024)
                        if not block:
                            break
                        if received == 0:
                            lower = block.lstrip().lower()
                            if lower.startswith((b'<!doctype html', b'<html', b'version https://git-lfs.github.com/spec/')):
                                raise DownloadError("Received HTML or a Git LFS pointer instead of the artifact")
                        if limit is not None and received + len(block) > limit:
                            raise DownloadError('Transfer exceeded expected size; partial file preserved')
                        stream.write(block)
                        received += len(block)
                        if progress:
                            progress(received, total)
                    stream.flush()
                    os.fsync(stream.fileno())
        except HTTPError as exc:
            raise DownloadError(f'HTTP {exc.code} while downloading {destination.name}; any partial data is kept') from exc
        except (URLError, OSError, HTTPException) as exc:
            received = part.stat().st_size if part.is_file() else 0
            raise DownloadError(f'Download interrupted after {received} bytes; retry to resume: {part} ({exc})') from exc
        if (limit is not None and received < limit) or (total is not None and received < total):
            expected_total = total if total is not None else f'at least {limit}'
            raise DownloadError(f'Incomplete download ({received}/{expected_total} bytes); retry to resume: {part}')
        actual = sha256(part)
        if digest is not None and actual != digest:
            saved = _preserve_partial(part)
            metadata.unlink(missing_ok=True)
            raise DownloadError(f'SHA256 mismatch for complete artifact; preserved: {saved}')
        _publish(part, destination, metadata, identity, actual)
        return destination


def unpack_source(archive, destination, *, max_bytes=4*1024**3):
    """Extract one GitHub source root with traversal/symlink/expansion checks."""
    destination = Path(destination).absolute()
    if destination.exists():
        raise DownloadError(f"Source directory already exists: {destination}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.source-', dir=destination.parent) as temporary:
        root = Path(temporary)
        with zipfile.ZipFile(archive) as package:
            members = package.infolist()
            if sum(m.file_size for m in members) > max_bytes:
                raise DownloadError("Source archive exceeds extraction budget")
            tops = set()
            seen = set()
            for member in members:
                path = Path(member.filename)
                if '\\' in member.filename or path.is_absolute() or '..' in path.parts or not path.parts:
                    raise DownloadError("Unsafe path in source archive")
                if stat.S_ISLNK(member.external_attr >> 16):
                    raise DownloadError("Source archive contains a symlink; use an inspected local source directory")
                if member.filename in seen:
                    raise DownloadError("Duplicate path in source archive")
                seen.add(member.filename)
                tops.add(path.parts[0])
            if len(tops) != 1:
                raise DownloadError("Expected one source directory in the archive")
            for member in members:
                target = inside(root, member.filename)
                if member.is_dir():
                    target.mkdir(parents=True, exist_ok=True)
                else:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with package.open(member) as source, target.open('wb') as out:
                        shutil.copyfileobj(source, out)
        os.replace(root / next(iter(tops)), destination)
    return destination


def _file_action(asset, root, kind):
    target = inside(root, asset['path'])
    bundle = asset.get('bundle') or {}
    direct_url = asset.get('url') or bundle.get('url')
    url = direct_url or asset.get('manual_url')
    filename = asset.get('download_filename')
    if filename is None and direct_url:
        name = Path(unquote(urlparse(direct_url).path)).name
        filename = name if '.' in name else None
    return dict(asset, kind=kind, destination=str(target),
                mode='automatic' if direct_url else 'manual', url=url,
                download_filename=filename, archive_member=bundle.get('member_suffix'),
                present=target.is_file())


def asset_plan(card, model_path, source_path, data_path):
    """Describe asset acquisition and resolved destinations without writing or fetching."""
    if not card.get('runnable', True):
        return []
    actions = [_file_action(asset, model_path, 'model') for asset in card['files']]
    source = card['source']
    required = source.get('required_files', [])
    archive_name = source.get('download_filename')
    if not archive_name and source.get('archive_url') and source.get('repository') and source.get('revision'):
        repository = source['repository'].rstrip('/').rsplit('/', 1)[-1]
        archive_name = f"{repository}-{source['revision']}.zip"
    actions.append(dict(kind='source', path='source', destination=str(source_path),
                        mode='automatic' if source.get('archive_url') else 'manual',
                        url=source.get('archive_url') or source.get('manual_url') or source.get('repository'),
                        download_filename=archive_name, revision=source.get('revision'),
                        repository=source.get('repository'),
                        required_files=required, present=source_path.is_dir() and all(
                            inside(source_path, relative).is_file() for relative in required)))
    data_assets = {asset['path']: asset for asset in card.get('data_assets', [])}
    for relative in card.get('data_files', []):
        path = relative.removeprefix('data/')
        data_assets.setdefault(path, {'path': path, 'manual_url': source.get('repository')})
    actions.extend(_file_action(asset, data_path, 'data') for asset in data_assets.values())
    return actions


def _shared_bundle(bundle, cache_dir, model_path, model_library, *, timeout, progress):
    digest = bundle['sha256']
    shared = inside(cache_root(cache_dir)/'archives'/'sha256', digest)
    legacy = inside(model_path/'.bundles', digest)
    shared_part = shared.with_name(shared.name+'.part')
    if not shared.exists() and not shared_part.exists():
        candidates = [legacy]
        if model_library is not None:
            for layout in ('*', '*/*/*/*'):
                for pattern in (digest, digest+'.part', digest+'.part.invalid'):
                    candidates.extend(path.with_name(digest)
                                      for path in Path(model_library).glob(f'{layout}/.bundles/{pattern}'))
        candidates = [path for path in dict.fromkeys(candidates) if path.parent.is_dir()]
        with file_lock(shared.with_name(shared.name+'.lock')):
            if not shared.exists() and not shared_part.exists():
                for candidate in sorted(candidates, key=lambda path: not path.is_file()):
                    with file_lock(candidate.with_name(candidate.name+'.lock')):
                        if _reuse_legacy_download(bundle, candidate, shared, shared_part, allow_link=True):
                            break
    return fetch_file(bundle, shared, timeout=timeout, progress=progress)


def _reuse_legacy_download(asset, legacy, shared, shared_part, *, allow_link=False, allow_partial=True):
    if _verify(legacy, asset):
        if allow_link:
            try:
                os.link(legacy, shared)
                return True
            except OSError:
                pass
        source, target = legacy, shared
    elif allow_partial:
        identity = {key: asset.get(key) for key in ('url', 'sha256', 'bytes')}
        source = legacy.with_name(legacy.name+'.part')
        metadata = legacy.with_name(legacy.name+'.part.json')
        if not source.is_file() and not metadata.exists():
            source = legacy.with_name(legacy.name+'.part.invalid')
            if (shared_part.with_name(shared_part.name+'.invalid').exists() or not source.is_file()
                    or identity['bytes'] is None or not 0 < source.stat().st_size < identity['bytes']):
                return False
        elif not (source.is_file() and metadata.is_file() and json.loads(metadata.read_text()) == identity):
            return False
        target = shared_part
        write_json(shared.with_name(shared.name+'.part.json'), identity)
    else:
        return False
    with tempfile.TemporaryDirectory(dir=shared.parent) as temporary:
        copy = Path(temporary)/target.name
        shutil.copyfile(source, copy)
        if target == shared and not _verify(copy, asset):
            return False
        copy.replace(target)
    return True


def _fetch_direct(asset, target, cache_dir, *, model_library=None, timeout, progress):
    if not asset.get('shared_download'):
        return fetch_file(asset, target, timeout=timeout, progress=progress)
    shared = inside(cache_root(cache_dir)/'files'/'sha256', asset['sha256'])
    with file_lock(target.with_name(target.name+'.lock')):
        if target.exists() and not _verify(target, asset):
            raise DownloadError(f'Existing file does not match manifest; preserved: {target}')
        shared_part = shared.with_name(shared.name+'.part')
        if not shared.exists() and not shared_part.exists():
            with file_lock(shared.with_name(shared.name+'.lock')):
                if not shared.exists() and not shared_part.exists():
                    reused = _reuse_legacy_download(asset, target, shared, shared_part)
                    if not reused and model_library is not None:
                        candidates = (Path(model_library).glob(f"{layout}/{asset['path']}")
                                      for layout in ('*', '*/*/*/*'))
                        for candidate in (path for group in candidates for path in group):
                            if candidate != target and _reuse_legacy_download(
                                    asset, candidate, shared, shared_part, allow_partial=False):
                                break
        if target.exists():
            return target
        fetch_file(asset, shared, timeout=timeout, progress=progress)
        with tempfile.TemporaryDirectory(dir=target.parent) as temporary:
            copy = Path(temporary)/target.name
            shutil.copyfile(shared, copy)
            copy.replace(target)
    return target


def download_model(card, model_path, source_path=None, *, data_path=None, timeout=30, progress=None,
                   available_only=False, cache_dir=None, model_library=None):
    """Fetch resolvable assets and report manual requirements explicitly."""
    model_path = Path(model_path).absolute()
    source_path = Path(source_path or model_path/'source').absolute()
    data_path = Path(data_path or source_path/'data').absolute()
    actions = asset_plan(card, model_path, source_path, data_path)
    invalid_manual = {asset['path'] for asset in card['files'] if not asset.get('url')
                      and not asset.get('bundle') and not _verify(inside(model_path, asset['path']), asset)}
    missing = [action for action in actions if action['mode'] == 'manual' and (
        not action['present'] or (action['kind'] == 'model' and action['path'] in invalid_manual))]
    if missing and not available_only:
        detail = '\n'.join(f"  {action['destination']}  ({action['url'] or 'see model guide'})" for action in missing)
        raise DownloadError(f'Manual files required before a complete download:\n{detail}')
    archives = {}
    for asset in card['files']:
        if not asset.get('url') and not asset.get('bundle'):
            continue
        target = inside(model_path, asset['path'])
        if asset.get('url') and asset.get('shared_download'):
            _fetch_direct(asset, target, cache_dir, model_library=model_library, timeout=timeout, progress=progress)
            continue
        if _verify(target, asset):
            continue
        if target.exists():
            raise DownloadError(f'Existing file does not match manifest; preserved: {target}')
        if asset.get('bundle') and not asset.get('url'):
            bundle = asset['bundle']
            digest = bundle['sha256']
            if digest not in archives:
                archives[digest] = _shared_bundle(bundle, cache_dir, model_path, model_library,
                                                  timeout=timeout, progress=progress)
            extract_member(archives[digest], bundle['member_suffix'], asset, target)
        else:
            fetch_file(asset, target, timeout=timeout, progress=progress)
    if not source_path.is_dir() and card['source'].get('archive_url'):
        with file_lock(source_path.parent/('.'+source_path.name+'.lock')):
            if not source_path.is_dir():
                url = card['source']['archive_url']
                import hashlib
                cache_name = hashlib.sha256(url.encode()).hexdigest()+'.zip'
                legacy = source_path.parent/'.archives'/cache_name
                shared = cache_root(cache_dir)/'archives'/'source'/cache_name
                archive_path = legacy if legacy.exists() or legacy.with_name(cache_name+'.part').exists() else shared
                archive = fetch_file({'url': url, 'path': cache_name}, archive_path, timeout=timeout)
                unpack_source(archive, source_path)
                write_json(source_path/'.invdestool-source.json', card['source'])
    if card['source'].get('archive_url') or not available_only:
        for relative in card['source'].get('required_files', []):
            if not inside(source_path, relative).is_file():
                raise DownloadError(f'Source checkout is incomplete; required file missing: {source_path/relative}')
    for asset in card.get('data_assets', []):
        _fetch_direct(asset, inside(data_path, asset['path']), cache_dir, timeout=timeout, progress=progress)
    return {'model_path': str(model_path), 'source_path': str(source_path), 'manual_required': missing,
            'manual_instructions': card.get('manual_instructions')}


def extract_member(archive, suffix, asset, destination):
    """Copy exactly one regular file from a verified release bundle, then hash it."""
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with file_lock(destination.with_name(destination.name+'.lock')):
        if destination.exists():
            if _verify(destination, asset):
                return destination
            raise DownloadError(f'Existing file does not match manifest: {destination}')
        if zipfile.is_zipfile(archive):
            package = zipfile.ZipFile(archive)
            matches = [m for m in package.infolist() if m.filename == suffix or m.filename.endswith('/'+suffix)]
            if len(matches) != 1 or matches[0].is_dir() or stat.S_ISLNK(matches[0].external_attr >> 16):
                package.close()
                raise DownloadError('Expected exactly one regular bundle member: '+suffix)
            size = matches[0].file_size
            stream = package.open(matches[0])
        else:
            package = tarfile.open(archive, 'r:*')
            matches = [m for m in package.getmembers() if m.name == suffix or m.name.endswith('/'+suffix)]
            if len(matches) != 1 or not matches[0].isfile():
                package.close()
                raise DownloadError('Expected exactly one regular bundle member: '+suffix)
            size = matches[0].size
            stream = package.extractfile(matches[0])
        fd, temp = tempfile.mkstemp(prefix='.extract-', dir=destination.parent)
        try:
            with package, stream, os.fdopen(fd, 'wb') as output:
                if asset.get('bytes') is not None and size != asset['bytes']:
                    raise DownloadError('Unexpected size for bundle member: '+suffix)
                shutil.copyfileobj(stream, output)
            if not _verify(Path(temp), asset):
                raise DownloadError('Extracted bundle member failed hash/size verification: '+suffix)
            os.replace(temp, destination)
        finally:
            Path(temp).unlink(missing_ok=True)
        return destination
