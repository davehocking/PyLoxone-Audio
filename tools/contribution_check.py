"""Trusted IO seam for the existing preflight, not a publisher or authenticator.

Use separately reviewed primary inputs outside the candidate checkout. Hashes
bind bytes; they do not authenticate review JSON or establish claim truth.
Actual target discovery and owner authority stay with the trusted caller.
"""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys
from urllib.parse import urlsplit, unquote

sys.path.insert(0,str(Path(__file__).resolve().parent))
import contract_collect as collector
import contract_gate as gate

MAX_BYTES=2_000_000


def _read(root,name):
    path=root/name
    if path.is_symlink() or not path.is_file() or path.stat().st_size>MAX_BYTES:
        raise ValueError('Missing, linked or oversized accepted input: '+name)
    return path.read_bytes()


def _json(root,name):
    return json.loads(_read(root,name))


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def check(repo,revision,intent='home_only',kind='local_prepare',visibility='local',trusted=None,operation=None):
    classification=gate.classify_public_scope(intent,kind,visibility)
    result={'classification':classification,'passed':False,'violations':()}
    if classification=='exempt_home':
        result['passed']=True
        return result
    if classification in ('invalid','unresolved_target'):
        result['violations']=(('SCOPE',classification),)
        return result
    if trusted is None:
        result['violations']=(('INPUT','trusted_contract'),)
        return result
    violations=set()
    try:
        root=Path(trusted).resolve(strict=True)
        if '.private' in root.parts or root.is_relative_to(Path(repo).resolve()):
            raise ValueError('Accepted policy must be selected outside candidate checkout')
        contract=_json(root,'source-contract.json')
        requirements=_json(root,'requirements.json')
        policy=_json(root,'policy.json')
        dependency=_json(root,'dependency.json')
        identity=contract['identity']
        for field,name in [('contract','requirements.json'),('policy','policy.json'),('oracle','oracle.py'),('dependency','dependency.json')]:
            if identity[field]!=_sha(_read(root,name)):
                violations.add(('TRUST_BINDING',field))
        for field in ('allowed_paths','allowed_symbols','protected','reconstructed'):
            if contract[field]!=requirements[field]:
                violations.add(('REQUIREMENT',field))
        source=collector.collect_source(repo,identity['baseline'],revision,contract,policy)
        violations.update(gate.source_violations(contract,source))
        result['source_identity']=source['identity']
        if classification=='publication_check':
            expected=_json(root,'evidence-contract.json')
            evidence=_json(root,'evidence.json')
            reviews=_json(root,'reviews.json')
            if expected['identity']!=identity:
                violations.add(('TRUST_BINDING','evidence_contract'))
            if set(expected['required_scopes'])!=set(gate.SCOPE_VALUES):
                violations.add(('REQUIREMENT','review_scopes'))
            for field in ('required_cases','required_scopes'):
                if field not in requirements or expected[field]!=requirements[field]:
                    violations.add(('REQUIREMENT',field))
            if type(dependency.get('accepted')) is not bool or expected['dependency_accepted']!=dependency['accepted']:
                violations.add(('TRUST_BINDING','dependency_acceptance'))
            raw_sha=_sha(_read(root,'raw.log'))
            if expected['raw_sha256']!=raw_sha:
                violations.add(('RAW_PROVENANCE','raw.log'))
            violations.update(gate.evidence_violations(expected,evidence,reviews))
            claims=_json(root,'claims.json')
            claims_sha=_sha(_read(root,'claims.txt'))
            if claims['text_sha256']!=claims_sha:
                violations.add(('CLAIMS_BINDING','actual_text'))
            accepted=_json(root,'accepted-operation.json')
            if operation is None:
                violations.add(('INPUT','actual_operation'))
            else:
                if operation['kind']!=kind:
                    violations.add(('OPERATION','actual_kind'))
                if operation['claims_sha256']!=claims_sha:
                    violations.add(('CLAIMS_BINDING','actual_operation'))
                violations.update(gate.publication_violations(operation,claims,accepted))
    except (OSError,ValueError,TypeError,KeyError,collector.subprocess.SubprocessError):
        # Fixed safe subject only: no exception rendering of external inputs.
        violations.add(('INPUT','invalid_or_missing_accepted_input'))
    result['violations']=tuple(sorted(violations))
    result['passed']=not violations
    return result


def ref_updates(text):
    """Preserve the exact four Git-provided tokens, including deletions/tags."""
    rows=[]
    for line in text.splitlines():
        fields=line.split()
        if len(fields)!=4:
            raise ValueError('Malformed pre-push input')
        row=dict(zip(('local_ref','local_sha','remote_ref','remote_sha'),fields))
        if not all(gate._text(row[k]) for k in ('local_ref','remote_ref')) or not all(gate._hex(row[k]) for k in ('local_sha','remote_sha')) or len(row['local_sha'])!=len(row['remote_sha']):
            raise ValueError('Malformed outgoing identity')
        rows.append(row)
    return rows


def destination_visibility(repo,urls):
    """Discover every push target; never infer private from a home-only label.

    Only existing local directories and exact github.com repository identities
    are resolved here. Other transports stay unknown, not assumed public/private.
    """
    values=[]
    for url in urls:
        match=re.fullmatch(r'(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)',url)
        if match:
            owner,name=match.groups()
            if name.endswith('.git'):name=name[:-4]
            if not owner or not name:
                values.append('unknown');continue
            try:
                response=subprocess.run(['gh','api','repos/'+owner+'/'+name,'--jq','.private'],cwd=repo,capture_output=True,text=True,timeout=25)
                value=response.stdout.strip()
                values.append(('private' if value=='true' else 'public') if response.returncode==0 and value in ('true','false') else 'unknown')
            except (OSError,subprocess.SubprocessError):
                values.append('unknown')
        else:
            parsed=urlsplit(url)
            if parsed.scheme=='file' and parsed.netloc in ('','localhost') and not parsed.query and not parsed.fragment:
                path=Path(unquote(parsed.path))
            elif not parsed.scheme and ':' not in url:
                path=Path(url)
                if not path.is_absolute():path=Path(repo)/path
            else:
                values.append('unknown');continue
            values.append('local' if '.private' not in path.parts and path.is_dir() else 'unknown')
    if not values or 'unknown' in values:return 'unknown'
    if 'public' in values:return 'public'
    return 'private' if 'private' in values else 'local'


def git_operation(urls,updates,claims,authority):
    return {'kind':'git_push','destinations':list(urls),'refs':updates,
            'payload_sha256':_sha(json.dumps(updates,sort_keys=True,separators=(',',':')).encode()),
            'claims_sha256':_sha(claims),'authority':authority}
