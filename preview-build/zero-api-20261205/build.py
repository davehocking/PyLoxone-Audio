"""Build the pinned complete preview from clean committed host bytes.

Usage: python build.py --host-source /path/to/host --output /new/path/preview.zip
No dependency installation, network, HA access, configuration or live mutation.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import subprocess
import zipfile

HERE = Path(__file__).resolve().parent


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def build(host, output):
    prov = json.loads((HERE / 'PROVENANCE.json').read_text())
    host = Path(host).resolve(strict=True)
    output = Path(output)
    if output.exists() or output.is_symlink():
        raise ValueError('Use a new output path; published artifacts are immutable')
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=host)
    if git('rev-parse', 'HEAD').decode().strip() != prov['host_commit']:
        raise ValueError('Wrong source commit')
    if git('rev-parse', 'HEAD^{tree}').decode().strip() != prov['host_tree']:
        raise ValueError('Wrong source tree')
    if git('status', '--porcelain', '--untracked-files=normal'):
        raise ValueError('Host source must be clean')
    bodies = {}
    for name, expected in prov['shipping_files'].items():
        path = PurePosixPath(name)
        if path.is_absolute() or '..' in path.parts or '.private' in path.parts or '\\' in name:
            raise ValueError('Unsafe member')
        raw = git('show', prov['host_commit'] + ':' + name)
        if digest(raw) != expected:
            raise ValueError('Source member differs: ' + name)
        bodies[name] = raw
    for name, expected in prov['guide_files'].items():
        if name not in {'START-HERE.md', 'INSTALL.md', 'TESTING.md'}:
            raise ValueError('Unexpected guide')
        raw = (HERE / name).read_bytes()
        if digest(raw) != expected:
            raise ValueError('Guide changed; explicitly refresh provenance')
        bodies[name] = raw
    bodies['PROVENANCE.json'] = (HERE / 'PROVENANCE.json').read_bytes()
    bodies['VERSIONS.json'] = (json.dumps({k: v for k, v in prov.items() if k not in {'shipping_files', 'guide_files'}}, sort_keys=True, indent=2) + '\n').encode()
    bodies['SHA256SUMS'] = ''.join(digest(raw) + '  ' + name + '\n' for name, raw in sorted(bodies.items())).encode()
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('xb') as stream, zipfile.ZipFile(stream, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, raw in sorted(bodies.items()):
            info = zipfile.ZipInfo(name, (2026, 12, 5, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | 0o644) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, raw, compresslevel=9)
    print(digest(output.read_bytes()) + '  ' + output.name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--host-source', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    build(args.host_source, args.output)
