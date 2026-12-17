"""Primary-owned real preflight seam; synthetic/local targets only."""
import importlib.util
from pathlib import Path
import unittest
import hashlib
import json
import copy
import subprocess
import tempfile
import os
import sys
from unittest.mock import patch


ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('contribution_check',ROOT/'tools/contribution_check.py')
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class ContributionScope(unittest.TestCase):
    def test_home_only_local_preparation_needs_no_new_paperwork(self):
        result=module.check(ROOT,'HEAD',intent='home_only')
        self.assertTrue(result['passed'])
        self.assertEqual(result['classification'],'exempt_home')

    def test_public_prepare_without_independent_contract_is_blocked(self):
        result=module.check(ROOT,'HEAD',intent='public')
        self.assertFalse(result['passed'])
        self.assertIn(('INPUT','trusted_contract'),result['violations'])

    def test_home_label_cannot_exempt_actual_public_operation(self):
        result=module.check(ROOT,'HEAD',intent='home_only',kind='git_push',visibility='public')
        self.assertFalse(result['passed'])
        self.assertEqual(result['classification'],'publication_check')

    def test_unresolved_outward_target_blocks_even_home_label(self):
        result=module.check(ROOT,'HEAD',intent='home_only',kind='git_push',visibility='unknown')
        self.assertFalse(result['passed'])
        self.assertEqual(result['classification'],'unresolved_target')

def sha(raw):
    return hashlib.sha256(raw).hexdigest()


class ContributionFixture(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.repo=self.root/'repo';self.repo.mkdir()
        self.trusted=self.root/'accepted-inputs';self.trusted.mkdir()
        self.git('init','-q');self.git('config','user.name','Synthetic');self.git('config','user.email','synthetic@example.invalid')
        (self.repo/'src').mkdir()
        self.path='src/example.py'
        self.base_bytes=b'class A:\n    def wire(self):\n        """protected default"""\n        return 1\n    def command(self):\n        return 2\n'
        (self.repo/self.path).write_bytes(self.base_bytes)
        self.git('add',self.path);self.git('commit','-qm','baseline')
        self.base=self.git('rev-parse','HEAD')
        self.note='        # independently frozen insertion-only scope control\n'
        offset=self.base_bytes.index(b'        return 2')
        (self.repo/self.path).write_bytes(self.base_bytes[:offset]+self.note.encode()+self.base_bytes[offset:])
        self.git('add',self.path);self.git('commit','-qm','scope-only insertion control')
        self.candidate=self.git('rev-parse','HEAD')
        protected=[{'id':self.path+'::A.wire','sha256':sha(b'    def wire(self):\n        """protected default"""\n        return 1\n')}]
        reconstructed=[{'id':self.path,'sha256':sha(self.base_bytes)}]
        self.save('requirements.json',{'source':'SYNTHETIC fixture authority, not actual product review','required_cases':['scope-control'],'required_scopes':['contract','default_compatibility','code','claims'],'allowed_paths':[self.path],'allowed_symbols':[self.path+'::A',self.path+'::A.command'],'protected':protected,'reconstructed':reconstructed})
        self.save('policy.json',{'production_roots':['src/'],'patches':{self.path:[{'offset':offset,'old':'','new':self.note}]}})
        (self.trusted/'oracle.py').write_text('assert True  # synthetic scope receipt only\n')
        self.save('dependency.json',{'accepted':True,'label':'synthetic no-dependency-change'})
        identity={'baseline':self.base,'candidate':self.git('rev-parse',self.candidate+'^{tree}'),**{key:sha((self.trusted/name).read_bytes()) for key,name in [('contract','requirements.json'),('policy','policy.json'),('oracle','oracle.py'),('dependency','dependency.json')]}}
        required=json.loads((self.trusted/'requirements.json').read_text())
        self.source_contract={'identity':identity,'allowed_paths':required['allowed_paths'],'allowed_symbols':required['allowed_symbols'],'protected':[{'id':self.path+'::A.wire','sha256':sha(b'    def wire(self):\n        """protected default"""\n        return 1\n')}],'reconstructed':[{'id':self.path,'sha256':sha(self.base_bytes)}]}
        self.save('source-contract.json',self.source_contract)
        runner=subprocess.run(['python3',str(self.trusted/'oracle.py')],capture_output=True)
        self.assertEqual(runner.returncode,0)
        (self.trusted/'raw.log').write_bytes(runner.stdout+runner.stderr)
        raw=sha((self.trusted/'raw.log').read_bytes())
        self.save('evidence-contract.json',{'identity':identity,'required_cases':['scope-control'],'required_scopes':['contract','default_compatibility','code','claims'],'implementer':'SYNTHETIC-implementer','dependency_accepted':True,'raw_sha256':raw})
        self.save('evidence.json',{'identity':identity,'cases':[{'id':'scope-control','outcome':'pass'}],'runner':{'exit_code':0,'raw_sha256':raw}})
        self.save('reviews.json',[{'identity':identity,'reviewer':'SYNTHETIC-independent','implementer':'SYNTHETIC-implementer','scopes':['contract','default_compatibility','code','claims'],'accepted':True}])
        (self.trusted/'claims.txt').write_text('SYNTHETIC scope control, NOT API implementation or firmware acceptance.\n')
        claim=sha((self.trusted/'claims.txt').read_bytes())
        self.operation={'kind':'git_push','destinations':['local-bare-fixture'],'refs':[{'local_ref':'refs/heads/control','local_sha':self.candidate,'remote_ref':'refs/heads/control','remote_sha':'0'*40}],'payload_sha256':sha(b'fixture exact ref payload'),'claims_sha256':claim,'authority':'SYNTHETIC-LOCAL-ONLY'}
        self.save('accepted-operation.json',self.operation)
        self.save('claims.json',{'text_sha256':claim,'reviewed_sha256':claim,'accepted':True})

    def git(self,*args):
        return subprocess.check_output(['git',*args],cwd=self.repo,text=True).strip()

    def save(self,name,value):
        (self.trusted/name).write_text(json.dumps(value,indent=2)+'\n')

    def test_publication_cannot_shrink_cases_without_requirement_binding(self):
        required=json.loads((self.trusted/'requirements.json').read_text())
        required.pop('required_cases',None);required.pop('required_scopes',None)
        self.save('requirements.json',required)
        contract=json.loads((self.trusted/'source-contract.json').read_text())
        contract['identity']['contract']=sha((self.trusted/'requirements.json').read_bytes())
        self.save('source-contract.json',contract)
        expected=json.loads((self.trusted/'evidence-contract.json').read_text())
        expected['identity']=contract['identity'];expected['required_cases']=[]
        self.save('evidence-contract.json',expected)
        evidence=json.loads((self.trusted/'evidence.json').read_text())
        evidence['identity']=contract['identity'];evidence['cases']=[]
        self.save('evidence.json',evidence)
        reviews=json.loads((self.trusted/'reviews.json').read_text())
        reviews[0]['identity']=contract['identity'];self.save('reviews.json',reviews)
        result=module.check(self.repo,self.candidate,intent='public',kind='git_push',visibility='local',trusted=self.trusted,operation=self.operation)
        self.assertFalse(result['passed'],result)
        self.assertIn(('REQUIREMENT','required_cases'),result['violations'])
        self.assertIn(('REQUIREMENT','required_scopes'),result['violations'])

    def test_real_git_insertion_control_passes_scope_only(self):
        result=module.check(self.repo,self.candidate,intent='public',trusted=self.trusted)
        self.assertTrue(result['passed'],result)
        self.assertEqual(result['classification'],'scope_check')
        self.assertEqual(result['violations'],())

    def cli(self,*args):
        return subprocess.run(['python3',str(ROOT/'tools/preflight.py'),'publish-check',*map(str,args)],cwd=self.repo,capture_output=True,text=True)

    def test_actual_preflight_scope_entrypoint_positive(self):
        result=self.cli('--kind','local_prepare','--intent','public','--ref',self.candidate,'--contract-dir',self.trusted)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertIn('scope_check',result.stdout)

    def test_actual_preflight_local_bare_publication_positive(self):
        bare=self.root/'destination.git'
        subprocess.run(['git','init','--bare','-q',str(bare)],check=True)
        self.git('remote','add','fixture',str(bare))
        refs=self.operation['refs']
        self.operation['destinations']=[str(bare)]
        self.operation['payload_sha256']=sha(json.dumps(refs,sort_keys=True,separators=(',',':')).encode())
        self.save('accepted-operation.json',self.operation)
        updates=self.root/'updates.txt'
        row=refs[0]
        updates.write_text(' '.join(row[k] for k in ['local_ref','local_sha','remote_ref','remote_sha'])+'\n')
        result=self.cli('fixture','--intent','public','--ref',self.candidate,'--contract-dir',self.trusted,'--authority','SYNTHETIC-LOCAL-ONLY','--updates',updates)
        self.assertEqual(result.returncode,0,result.stderr)
        self.git('push','-q','fixture',self.candidate+':refs/heads/control')
        actual=subprocess.check_output(['git','--git-dir',str(bare),'rev-parse','refs/heads/control'],text=True).strip()
        self.assertEqual(actual,self.candidate)

    def test_refused_publications_leave_real_local_target_unchanged(self):
        bare=self.root/'refused.git'
        subprocess.run(['git','init','--bare','-q',str(bare)],check=True)
        self.git('remote','add','fixture',str(bare))
        self.operation['destinations']=[str(bare)]
        self.operation['payload_sha256']=sha(json.dumps(self.operation['refs'],sort_keys=True,separators=(',',':')).encode())
        self.save('accepted-operation.json',self.operation)
        updates=self.root/'updates.txt';row=self.operation['refs'][0]
        updates.write_text(' '.join(row[k] for k in ['local_ref','local_sha','remote_ref','remote_sha'])+'\n')
        originals={p.name:p.read_bytes() for p in self.trusted.iterdir() if p.is_file()}
        def edit(name,action):
            value=json.loads((self.trusted/name).read_text());action(value);self.save(name,value)
        mutations=[
            ('missing-contract',lambda:(self.trusted/'source-contract.json').unlink(),'INPUT'),
            ('missing-oracle',lambda:(self.trusted/'oracle.py').unlink(),'INPUT'),
            ('missing-raw',lambda:(self.trusted/'raw.log').unlink(),'INPUT'),
            ('missing-claims',lambda:(self.trusted/'claims.json').unlink(),'INPUT'),
            ('missing-accepted-operation',lambda:(self.trusted/'accepted-operation.json').unlink(),'INPUT'),
            ('stale-case-contract',lambda:edit('evidence-contract.json',lambda r:r.__setitem__('required_cases',[])),'REQUIREMENT'),
            ('stale-scope-contract',lambda:edit('evidence-contract.json',lambda r:r.__setitem__('required_scopes',['code'])),'REQUIREMENT'),
            ('missing-evidence',lambda:(self.trusted/'evidence.json').unlink(),'INPUT'),
            ('missing-reviews',lambda:(self.trusted/'reviews.json').unlink(),'INPUT'),
            ('changed-raw',lambda:(self.trusted/'raw.log').write_text('CHANGED\n'),'RAW_PROVENANCE'),
            ('missing-case',lambda:edit('evidence.json',lambda r:r['cases'].pop()),'MISSING_CASE'),
            ('duplicate-case',lambda:edit('evidence.json',lambda r:r['cases'].append(copy.deepcopy(r['cases'][0]))),'DUPLICATE_CASE'),
            ('failed-case',lambda:edit('evidence.json',lambda r:r['cases'][0].__setitem__('outcome','fail')),'CASE_OUTCOME'),
            ('skipped-case',lambda:edit('evidence.json',lambda r:r['cases'][0].__setitem__('outcome','skip')),'CASE_OUTCOME'),
            ('failed-runner',lambda:edit('evidence.json',lambda r:r['runner'].__setitem__('exit_code',1)),'RUNNER'),
            ('unaccepted-dependency',lambda:edit('dependency.json',lambda r:r.__setitem__('accepted',False)),'TRUST_BINDING'),
            ('code-only-review',lambda:edit('reviews.json',lambda r:r[0].__setitem__('scopes',['code'])),'MISSING_REVIEW'),
            ('self-review',lambda:edit('reviews.json',lambda r:r[0].__setitem__('reviewer','SYNTHETIC-implementer')),'REVIEW_INDEPENDENCE'),
            ('stale-review',lambda:edit('reviews.json',lambda r:r[0]['identity'].__setitem__('candidate','0'*64)),'REVIEW_IDENTITY'),
            ('unreviewed-claims',lambda:edit('claims.json',lambda r:r.__setitem__('accepted',False)),'CLAIMS_REVIEW'),
            ('changed-claims',lambda:(self.trusted/'claims.txt').write_text('Unreviewed changed claim'),'CLAIMS_BINDING'),
            ('second-destination',lambda:edit('accepted-operation.json',lambda r:r['destinations'].append('second-target')),'OPERATION'),
            ('different-payload',lambda:edit('accepted-operation.json',lambda r:r.__setitem__('payload_sha256','0'*64)),'OPERATION'),
            ('different-authority',lambda:edit('accepted-operation.json',lambda r:r.__setitem__('authority','another-grant')),'OPERATION'),
            ('different-ref',lambda:edit('accepted-operation.json',lambda r:r['refs'][0].__setitem__('remote_ref','refs/tags/unreviewed')),'OPERATION'),
            ('different-local-ref',lambda:edit('accepted-operation.json',lambda r:r['refs'][0].__setitem__('local_ref','refs/heads/unreviewed')),'OPERATION'),
            ('different-local-sha',lambda:edit('accepted-operation.json',lambda r:r['refs'][0].__setitem__('local_sha','f'*40)),'OPERATION'),
            ('different-remote-sha',lambda:edit('accepted-operation.json',lambda r:r['refs'][0].__setitem__('remote_sha','f'*40)),'OPERATION'),
            ('different-kind',lambda:edit('accepted-operation.json',lambda r:r.__setitem__('kind','artifact_publish')),'INVALID_ACCEPTED'),
            ('rejected-review',lambda:edit('reviews.json',lambda r:r[0].__setitem__('accepted',False)),'REVIEW_REJECTED'),
            ('unknown-case',lambda:edit('evidence.json',lambda r:r['cases'][0].__setitem__('outcome','unknown')),'CASE_OUTCOME'),
            ('error-case',lambda:edit('evidence.json',lambda r:r['cases'][0].__setitem__('outcome','error')),'CASE_OUTCOME'),
            ('unrelated-case',lambda:edit('evidence.json',lambda r:r['cases'][0].__setitem__('id','unrelated')),'UNEXPECTED_CASE'),
        ]
        for key in ['baseline','candidate','contract','policy','oracle','dependency']:
            mutations.append(('stale-'+key,lambda key=key:edit('evidence.json',lambda r:r['identity'].__setitem__(key,'0'*64)),'IDENTITY'))
        for name,change,code in mutations:
            with self.subTest(name=name):
                for filename,raw in originals.items():(self.trusted/filename).write_bytes(raw)
                change()
                before=subprocess.run(['git','--git-dir',str(bare),'show-ref'],capture_output=True).stdout
                result=self.cli('fixture','--intent','public','--ref',self.candidate,'--contract-dir',self.trusted,'--authority','SYNTHETIC-LOCAL-ONLY','--updates',updates)
                if result.returncode==0:self.git('push','-q','fixture',self.candidate+':refs/heads/control')
                after=subprocess.run(['git','--git-dir',str(bare),'show-ref'],capture_output=True).stdout
                self.assertEqual(before,after,'Rejected target must remain unchanged')
                self.assertEqual(result.returncode,1,result.stdout+result.stderr)
                self.assertIn(code,result.stdout)

    def test_exact_branch_tag_update_and_deletion_payloads(self):
        bare=self.root/'refs.git';subprocess.run(['git','init','--bare','-q',str(bare)],check=True)
        self.git('remote','add','fixture',str(bare))
        self.git('update-ref','refs/heads/control',self.candidate)
        self.git('-c','user.name=Synthetic','-c','user.email=synthetic@example.invalid','tag','-a','control-tag','-m','synthetic annotated tag',self.candidate)
        tagged=self.git('rev-parse','refs/tags/control-tag')
        updates=self.root/'refs-updates.txt'
        def qualify(local_ref,local_sha,remote_ref,remote_sha):
            refs=[dict(zip(('local_ref','local_sha','remote_ref','remote_sha'),(local_ref,local_sha,remote_ref,remote_sha)))]
            self.operation.update(destinations=[str(bare)],refs=refs,payload_sha256=sha(json.dumps(refs,sort_keys=True,separators=(',',':')).encode()))
            self.save('accepted-operation.json',self.operation)
            updates.write_text(' '.join((local_ref,local_sha,remote_ref,remote_sha))+'\n')
            result=self.cli('fixture','--intent','public','--ref',self.candidate,'--contract-dir',self.trusted,'--authority','SYNTHETIC-LOCAL-ONLY','--updates',updates)
            self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        qualify('refs/heads/control',self.candidate,'refs/heads/control','0'*40)
        self.git('push','-q','fixture','refs/heads/control:refs/heads/control')
        self.assertEqual(subprocess.check_output(['git','--git-dir',str(bare),'rev-parse','refs/heads/control'],text=True).strip(),self.candidate)
        qualify('refs/tags/control-tag',tagged,'refs/tags/control-tag','0'*40)
        self.git('push','-q','fixture','refs/tags/control-tag:refs/tags/control-tag')
        self.assertEqual(subprocess.check_output(['git','--git-dir',str(bare),'rev-parse','refs/tags/control-tag'],text=True).strip(),tagged)
        self.git('commit','--allow-empty','-qm','same-source ref update')
        changed=self.git('rev-parse','HEAD');self.git('update-ref','refs/heads/control',changed)
        qualify('refs/heads/control',changed,'refs/heads/control',self.candidate)
        self.git('push','-q','fixture','refs/heads/control:refs/heads/control')
        self.assertEqual(subprocess.check_output(['git','--git-dir',str(bare),'rev-parse','refs/heads/control'],text=True).strip(),changed)
        qualify('(delete)','0'*40,'refs/heads/control',changed)
        self.git('push','-q','fixture',':refs/heads/control')
        self.assertNotEqual(subprocess.run(['git','--git-dir',str(bare),'show-ref','--verify','refs/heads/control'],capture_output=True).returncode,0)
        self.assertEqual(subprocess.check_output(['git','--git-dir',str(bare),'rev-parse','refs/tags/control-tag'],text=True).strip(),tagged)

    def test_remote_cannot_be_disguised_as_local_prepare(self):
        bare=self.root/'kind-bypass.git'
        subprocess.run(['git','init','--bare','-q',str(bare)],check=True)
        self.git('remote','add','fixture',str(bare))
        before=subprocess.run(['git','--git-dir',str(bare),'show-ref'],capture_output=True).stdout
        result=self.cli('fixture','--intent','home_only','--kind','local_prepare')
        if result.returncode==0:self.git('push','-q','fixture',self.candidate+':refs/heads/control')
        after=subprocess.run(['git','--git-dir',str(bare),'show-ref'],capture_output=True).stdout
        self.assertNotEqual(result.returncode,0,result.stdout)
        self.assertEqual(before,after)

    def test_home_label_with_discovered_public_remote_is_refused(self):
        # gh is a local, exact API fixture. No network/public writes occur.
        self.git('remote','add','public-fixture','https://github.com/SYNTHETIC/public-fixture.git')
        bin_dir=self.root/'bin';bin_dir.mkdir()
        calls=self.root/'gh-calls.jsonl'
        (bin_dir/'gh').write_text('#!'+sys.executable+'\nimport json,sys\nfrom pathlib import Path\nPath('+repr(str(calls))+').open("a").write(json.dumps(sys.argv[1:])+"\\n")\nprint("false")\n')
        (bin_dir/'gh').chmod(0o755)
        updates=self.root/'public-updates.txt'
        updates.write_text('refs/heads/control '+self.candidate+' refs/heads/control '+'0'*40+'\n')
        target=self.root/'public-mock-target.json';target.write_text('UNCHANGED')
        with patch.dict(os.environ,{'PATH':str(bin_dir)+os.pathsep+os.environ['PATH']}):
            result=self.cli('public-fixture','--intent','home_only','--updates',updates)
        if result.returncode==0:target.write_text('UNSAFE WRITE')
        self.assertEqual(result.returncode,1,result.stderr)
        self.assertIn('publication_check',result.stdout)
        self.assertIn('trusted_contract',result.stdout)
        self.assertEqual(target.read_text(),'UNCHANGED')
        self.assertEqual(json.loads(calls.read_text()),['api','repos/SYNTHETIC/public-fixture','--jq','.private'])

    def test_unknown_actual_transport_is_refused(self):
        self.git('remote','add','unknown-fixture','ssh://unknown.invalid/repository')
        updates=self.root/'unknown-updates.txt'
        updates.write_text('refs/heads/control '+self.candidate+' refs/heads/control '+'0'*40+'\n')
        result=self.cli('unknown-fixture','--intent','home_only','--updates',updates)
        self.assertEqual(result.returncode,1,result.stderr)
        self.assertIn('unresolved_target',result.stdout)

    def test_exact_fixture_publication_can_pass_all_comparisons(self):
        result=module.check(self.repo,self.candidate,intent='public',kind='git_push',visibility='local',trusted=self.trusted,operation=self.operation)
        self.assertTrue(result['passed'],result)
        self.assertEqual(result['classification'],'publication_check')


if __name__=='__main__':unittest.main()
