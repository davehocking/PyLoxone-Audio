"""Delivery-only checks; no network, HA, product-suite replay or publication."""
from pathlib import Path
import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[2]

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

preflight = load('delivery_preflight', ROOT / 'tools/preflight.py')
builder = load('delivery_builder', ROOT / 'preview-build/zero-api-20261205/build.py')

class PreviewSelection(unittest.TestCase):
    def test_canonical_profile_extracts_explicit_current_preview_not_legacy(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp);source = root/'source';source.mkdir();work=root/'work';work.mkdir();logs=root/'logs';logs.mkdir()
            for name, marker in [('old-preview.zip','legacy'),('current/new-preview.zip','current')]:
                archive=source/'preview-build'/name;archive.parent.mkdir(parents=True,exist_ok=True)
                with zipfile.ZipFile(archive,'w') as z:
                    z.writestr('VERSIONS.json',json.dumps({'home_assistant_test_target':'2026.12.0','marker':marker}))
            seen=[]
            def stage(argv,cwd,env,logs,label):
                if label=='build-distributions':
                    (source/'dist').mkdir();(source/'dist/x.whl').write_bytes(b'fixture');(source/'dist/x.tar.gz').write_bytes(b'fixture')
                if label=='native-preview-install':seen.append(json.loads((Path(argv[2])/'VERSIONS.json').read_text())['marker'])
            config={'python':f'{sys.version_info.major}.{sys.version_info.minor}','profile':'library','preview_archive':'preview-build/current/new-preview.zip'}
            with patch.object(preflight,'stage',side_effect=stage),patch.object(preflight,'metadata'),patch.object(preflight,'new_environment',return_value=Path(sys.executable)):
                preflight.run_profile(source,config,work,logs)
            self.assertEqual(seen,['current'])

    def test_selected_path_rejects_escape_missing_and_agent_policy(self):
        with tempfile.TemporaryDirectory() as temp:
            source=Path(temp)
            for name in ['../outside-preview.zip','preview-build/AGENTS.md','preview-build/missing-preview.zip','/absolute-preview.zip','preview-build/../outside-preview.zip']:
                with self.subTest(path=name),self.assertRaises((ValueError,RuntimeError)):
                    preflight.selected_preview(source,{'preview_archive':name})

    def test_legacy_default_is_retained_but_ambiguous_is_refused(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);(root/'preview-build').mkdir();a=root/'preview-build/old-preview.zip';a.write_bytes(b'fixture')
            self.assertEqual(preflight.selected_preview(root,{}),a)
            (root/'preview-build/second-preview.zip').write_bytes(b'fixture')
            with self.assertRaises(RuntimeError):preflight.selected_preview(root,{})

class PinnedBuilder(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.host=self.root/'host';self.host.mkdir();self.spec=self.root/'spec';self.spec.mkdir()
        self.git('init','-q');self.git('config','user.name','Synthetic');self.git('config','user.email','test@example.invalid')
        (self.host/'custom_components/loxone').mkdir(parents=True);self.body=b'# synthetic runtime only\n';(self.host/'custom_components/loxone/example.py').write_bytes(self.body)
        self.git('add','.');self.git('commit','-qm','fixture')
        self.guide=b'Guide\n';(self.spec/'START-HERE.md').write_bytes(self.guide)
        self.prov={'host_commit':self.git('rev-parse','HEAD'),'host_tree':self.git('rev-parse','HEAD^{tree}'),'shipping_files':{'custom_components/loxone/example.py':hashlib.sha256(self.body).hexdigest()},'guide_files':{'START-HERE.md':hashlib.sha256(self.guide).hexdigest()}}
        self.save()
    def git(self,*args):return subprocess.check_output(['git',*args],cwd=self.host,text=True).strip()
    def save(self):(self.spec/'PROVENANCE.json').write_text(json.dumps(self.prov))
    def build(self,name):
        with patch.object(builder,'HERE',self.spec):builder.build(self.host,self.root/name)
        return self.root/name
    def test_deterministic_complete_payload_and_member_checksums(self):
        a=self.build('a.zip');b=self.build('b.zip');self.assertEqual(a.read_bytes(),b.read_bytes())
        with zipfile.ZipFile(a) as z:
            for line in z.read('SHA256SUMS').decode().splitlines():
                expected,name=line.split('  ',1);self.assertEqual(hashlib.sha256(z.read(name)).hexdigest(),expected)
            self.assertEqual(z.read('custom_components/loxone/example.py'),self.body)
    def test_never_clobbers_existing_output(self):
        a=self.build('a.zip');before=a.read_bytes()
        with self.assertRaises(ValueError):self.build('a.zip')
        self.assertEqual(a.read_bytes(),before)
    def test_wrong_commit_tree_dirty_source_and_stale_guide_refused(self):
        for case in ['commit','tree','dirty','guide']:
            with self.subTest(case=case):
                original=json.loads(json.dumps(self.prov));guide=(self.spec/'START-HERE.md').read_bytes()
                if case=='commit':self.prov['host_commit']='0'*40
                if case=='tree':self.prov['host_tree']='0'*40
                if case=='dirty':(self.host/'extra.py').write_text('pass\n')
                if case=='guide':(self.spec/'START-HERE.md').write_text('stale')
                self.save()
                with self.assertRaises(ValueError):self.build(case+'.zip')
                self.prov=original;self.save();(self.spec/'START-HERE.md').write_bytes(guide)
                if (self.host/'extra.py').exists():(self.host/'extra.py').unlink()

if __name__=='__main__':unittest.main()
