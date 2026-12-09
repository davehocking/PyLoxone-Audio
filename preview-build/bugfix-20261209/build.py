"""Rebuild the exact complete preview from a pinned upstream component and overlay."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def build(base, output):
    provenance = json.loads((HERE / 'PROVENANCE.json').read_text())
    descriptor = ROOT / 'adapters/pyloxone/BASE.json'
    if sha(descriptor.read_bytes()) != provenance['base_spec_sha256']:
        raise ValueError('Wrong adapter descriptor')
    spec = json.loads(descriptor.read_text())
    for name, expected in spec['base_files'].items():
        if sha((base / name).read_bytes()) != expected:
            raise ValueError('Wrong upstream base: ' + name)
    if output.exists() or output.is_symlink():
        raise ValueError('Use a new output; published artifacts are immutable')
    bodies = {}
    for name, expected in provenance['shipping_files'].items():
        relative = PurePosixPath(name)
        if relative.is_absolute() or any(p in {'..', '.private'} for p in relative.parts) or '\\' in name:
            raise ValueError('Unsafe source member')
        if name.startswith('custom_components/loxone/'):
            source = ROOT / 'adapters/pyloxone/overlay' / name if name in spec['overlay_files'] else base / name
        else:
            source = HERE / name
        raw = source.read_bytes()
        if sha(raw) != expected:
            raise ValueError('Source differs: ' + name)
        bodies[name] = raw
    bodies['PROVENANCE.json'] = (HERE / 'PROVENANCE.json').read_bytes()
    bodies['VERSIONS.json'] = (json.dumps({k:v for k,v in provenance.items() if k != 'shipping_files'}, sort_keys=True, indent=2) + '\n').encode()
    bodies['SHA256SUMS'] = ''.join(sha(raw) + '  ' + name + '\n' for name, raw in sorted(bodies.items())).encode()
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('xb') as stream, zipfile.ZipFile(stream, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, raw in sorted(bodies.items()):
            info = zipfile.ZipInfo(name, (2026,12,9,0,0,0))
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | 0o644) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, raw, compresslevel=9)
    return sha(output.read_bytes())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--host-base', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    print(build(args.host_base, args.output) + '  ' + args.output.name)
