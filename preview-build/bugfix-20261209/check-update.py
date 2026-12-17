"""Read-only exact predecessor check; refuses customised audio targets before patching."""
from pathlib import Path
import hashlib,json,sys
EXPECTED = {'custom_components/loxone/_audio_build.py': 'ec948b332f817cfb8a92c68d9828c3d20bb90a751273dd409160754e1e99387c', 'custom_components/loxone/audio_grouping.py': '0673c09bf4512ab074c99ac4d6dec1444b45a575cc69446560b4396b5b787d24', 'custom_components/loxone/manifest.json': 'ac93cfcb0624b011d6de91de705cd5c8af637ff4ed939a163704167516e6d5e2'}
root=Path(sys.argv[1]).absolute()
for name,wanted in EXPECTED.items():
    p=root/name
    if any(v.is_symlink() for v in [p,*p.parents]) or not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=wanted:
        raise SystemExit('STOP: unsupported or customised audio predecessor: '+name)
print(json.dumps({'exact_audio_predecessor_files':len(EXPECTED),'passed':True,'changed_files':0}))
