"""Trusted collector tests. No network, household data or public mutation."""
import importlib.util
from pathlib import Path
import hashlib
import subprocess
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('contract_collect',ROOT/'tools/contract_collect.py')
collector=importlib.util.module_from_spec(spec)
if spec and spec.loader and (ROOT/'tools/contract_collect.py').exists():spec.loader.exec_module(collector)


class CollectionTests(unittest.TestCase):
    def test_exact_qualified_source_preserves_docstring_and_crlf(self):
        raw=b'class A:\r\n    def send(self):\r\n        """original salt\\0 docs"""\r\n        return 1\r\nclass B:\r\n    def send(self):\r\n        return 2\r\n'
        self.assertEqual(collector.symbol_bytes(raw,'A.send'),b'    def send(self):\r\n        """original salt\\0 docs"""\r\n        return 1\r\n')
        self.assertNotEqual(collector.symbol_bytes(raw,'A.send'),collector.symbol_bytes(raw,'B.send'))
        self.assertIsNone(collector.symbol_bytes(raw,'Missing.send'))

    def test_structure_enumerates_new_fields_signatures_and_exports(self):
        raw=b'__all__ = ["A"]\nclass A:\n    completion: object = None\n    def send(self, *, wait=False):\n        return None\n'
        self.assertEqual(set(collector.structure_hashes(raw)),{'@module','A','A.field:completion','A.send'})
        after=raw.replace(b'wait=False',b'wait=True')
        self.assertNotEqual(collector.structure_hashes(raw)['A.send'],collector.structure_hashes(after)['A.send'])

    def test_only_frozen_literal_insertions_reconstruct(self):
        base=b'def send(value):\n    return value\n'
        offset=base.index(b'    return')
        inserted=b'    # allowed fixture note\n'
        candidate=base[:offset]+inserted+base[offset:]
        edits=[{'offset':offset,'old':'','new':inserted.decode()}]
        self.assertEqual(collector.reconstruct(base,candidate,edits),base)
        self.assertNotEqual(collector.reconstruct(base,candidate.replace(b'return value',b'return None'),edits),base)
        self.assertNotEqual(collector.reconstruct(base,candidate.replace(b'allowed',b'unlisted'),edits),base)

    def test_untrusted_or_overlapping_edits_refused(self):
        for edits in [[{'offset':999,'old':'x','new':'z'}],[{'offset':0,'old':'a','new':'x'},{'offset':0,'old':'a','new':'y'}],[{'offset':False,'old':'','new':'x'}],[{'offset':0,'old':'','new':'x','ignore':True}]]:
            with self.subTest(edits=edits),self.assertRaises(ValueError):collector.reconstruct(b'abc',b'abc',edits)

    def test_collector_uses_exact_git_objects_not_dirty_worktree(self):
        with tempfile.TemporaryDirectory() as temp:
            repo=Path(temp)
            def git(*args):return subprocess.check_output(['git',*args],cwd=repo,text=True).strip()
            git('init','-q');git('config','user.name','Synthetic');git('config','user.email','synthetic@example.invalid')
            (repo/'src').mkdir();base_raw=b'class A:\n    def wire(self):\n        """protected docs"""\n        return 1\n'
            (repo/'src/a.py').write_bytes(base_raw);git('add','src/a.py');git('commit','-qm','base');base=git('rev-parse','HEAD')
            (repo/'src/a.py').write_bytes(base_raw.replace(b'return 1',b'return 2'))
            (repo/'src/new.py').write_text('def observer():\n    pass\n');git('add','src');git('commit','-qm','candidate');candidate=git('rev-parse','HEAD')
            (repo/'src/a.py').write_bytes(base_raw) # Dirty fake pristine must not hide actual committed violation.
            contract={'identity':{k:'a'*64 for k in ('baseline','candidate','contract','policy','oracle','dependency')},'protected':[{'id':'src/a.py::A.wire','sha256':hashlib.sha256(collector.symbol_bytes(base_raw,'A.wire')).hexdigest()}], 'reconstructed':[{'id':'src/a.py','sha256':hashlib.sha256(base_raw).hexdigest()}]}
            policy={'production_roots':['src/'],'patches':{}}
            result=collector.collect_source(repo,base,candidate,contract,policy)
            self.assertEqual(result['changed_paths'],['src/a.py','src/new.py'])
            self.assertIn('src/new.py::observer',result['changed_symbols'])
            self.assertIn('src/a.py::A.wire',result['changed_symbols'])
            self.assertEqual(result['identity']['baseline'],base)
            self.assertEqual(result['identity']['candidate'],git('rev-parse',candidate+'^{tree}'))
            self.assertNotEqual(result['protected'],contract['protected'])
            self.assertNotEqual(result['reconstructed'],contract['reconstructed'])
            self.assertEqual((repo/'src/a.py').read_bytes(),base_raw)

if __name__=='__main__':unittest.main()
