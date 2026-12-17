"""Pure public-contribution checks; trusted collectors own IO and provenance.

Empty violations mean these comparisons passed, not that JSON authenticates a
review, that claims are true, or that publication is authorised.
"""
IDENTITY_KEYS = frozenset(('baseline', 'candidate', 'contract', 'policy', 'oracle', 'dependency'))
SCOPE_VALUES = frozenset(('contract', 'default_compatibility', 'code', 'claims'))


def _text(value):
    return type(value) is str and bool(value) and not any(ord(c) < 32 for c in value)


def _hex(value, sizes=(40, 64)):
    return type(value) is str and len(value) in sizes and all(c in '0123456789abcdef' for c in value)


def _keys(value, names):
    return type(value) is dict and set(value) == set(names)


def _strings(value):
    return type(value) is list and all(_text(item) for item in value)


def _bindings(value):
    return _keys(value, IDENTITY_KEYS) and all(_hex(item) for item in value.values())


def _hash_rows(value):
    return type(value) is list and all(_keys(row, ('id', 'sha256')) and _text(row['id']) and _hex(row['sha256'], (64,)) for row in value)


def classify_public_scope(intent, operation, visibility):
    intents = ('home_only', 'public')
    operations = ('local_prepare', 'git_push', 'github_write', 'artifact_publish')
    visibilities = ('local', 'private', 'public', 'unknown')
    if type(intent) is not str or type(operation) is not str or type(visibility) is not str:
        return 'invalid'
    if intent not in intents or operation not in operations or visibility not in visibilities:
        return 'invalid'
    if operation == 'local_prepare':
        if visibility != 'local':
            return 'invalid'
        if intent == 'home_only':
            return 'exempt_home'
        return 'scope_check'
    if visibility == 'unknown':
        return 'unresolved_target'
    if intent == 'public' or visibility == 'public':
        return 'publication_check'
    return 'exempt_home'


def source_violations(contract, source_evidence):
    violations = []
    if not _keys(contract, ('identity', 'allowed_paths', 'allowed_symbols', 'protected', 'reconstructed')):
        return (('INVALID_CONTRACT', 'schema'),)
    if not (_bindings(contract['identity']) and _strings(contract['allowed_paths']) and _strings(contract['allowed_symbols']) and _hash_rows(contract['protected']) and _hash_rows(contract['reconstructed'])):
        return (('INVALID_CONTRACT', 'schema'),)
    contract_allowed_paths = set()
    for path in contract['allowed_paths']:
        if path in contract_allowed_paths:
            return (('INVALID_CONTRACT', 'schema'),)
        contract_allowed_paths.add(path)
    contract_allowed_symbols = set()
    for symbol in contract['allowed_symbols']:
        if symbol in contract_allowed_symbols:
            return (('INVALID_CONTRACT', 'schema'),)
        contract_allowed_symbols.add(symbol)
    contract_protected = {}
    for row in contract['protected']:
        if row['id'] in contract_protected:
            return (('INVALID_CONTRACT', 'schema'),)
        contract_protected[row['id']] = row['sha256']
    contract_reconstructed = {}
    for row in contract['reconstructed']:
        if row['id'] in contract_reconstructed:
            return (('INVALID_CONTRACT', 'schema'),)
        contract_reconstructed[row['id']] = row['sha256']
    if not _keys(source_evidence, ('identity', 'changed_paths', 'changed_symbols', 'protected', 'reconstructed')):
        return (('INVALID_SOURCE', 'schema'),)
    if not (_bindings(source_evidence['identity']) and _strings(source_evidence['changed_paths']) and _strings(source_evidence['changed_symbols']) and _hash_rows(source_evidence['protected']) and _hash_rows(source_evidence['reconstructed'])):
        return (('INVALID_SOURCE', 'schema'),)
    for key in IDENTITY_KEYS:
        if source_evidence['identity'][key] != contract['identity'][key]:
            violations.append(('IDENTITY', key))
    seen_paths = set()
    for path in source_evidence['changed_paths']:
        if path not in contract_allowed_paths:
            violations.append(('PATH_SCOPE', path))
        if path in seen_paths:
            violations.append(('DUPLICATE_PATH', path))
        else:
            seen_paths.add(path)
    seen_symbols = set()
    for symbol in source_evidence['changed_symbols']:
        if symbol not in contract_allowed_symbols:
            violations.append(('SYMBOL_SCOPE', symbol))
        if symbol in seen_symbols:
            violations.append(('DUPLICATE_SYMBOL', symbol))
        else:
            seen_symbols.add(symbol)
    seen_protected = set()
    for row in source_evidence['protected']:
        source_id = row['id']
        observed_hash = row['sha256']
        if source_id in seen_protected:
            violations.append(('DUPLICATE_PROTECTED', source_id))
        else:
            seen_protected.add(source_id)
        if source_id not in contract_protected:
            violations.append(('UNEXPECTED_PROTECTED', source_id))
        elif observed_hash != contract_protected[source_id]:
            violations.append(('HASH_PROTECTED', source_id))
    for required_id in contract_protected:
        if required_id not in seen_protected:
            violations.append(('MISSING_PROTECTED', required_id))
    seen_reconstructed = set()
    for row in source_evidence['reconstructed']:
        source_id = row['id']
        observed_hash = row['sha256']
        if source_id in seen_reconstructed:
            violations.append(('DUPLICATE_RECONSTRUCTED', source_id))
        else:
            seen_reconstructed.add(source_id)
        if source_id not in contract_reconstructed:
            violations.append(('UNEXPECTED_RECONSTRUCTED', source_id))
        elif observed_hash != contract_reconstructed[source_id]:
            violations.append(('HASH_RECONSTRUCTED', source_id))
    for required_id in contract_reconstructed:
        if required_id not in seen_reconstructed:
            violations.append(('MISSING_RECONSTRUCTED', required_id))
    return tuple(sorted(set(violations)))


def evidence_violations(contract, evidence, reviews):
    contract_names = ('identity', 'required_cases', 'required_scopes', 'implementer', 'dependency_accepted', 'raw_sha256')
    if not _keys(contract, contract_names):
        return (('INVALID_EVIDENCE_CONTRACT', 'schema'),)
    if not (_bindings(contract['identity']) and type(contract['required_cases']) is list and all(_text(item) for item in contract['required_cases']) and len(set(contract['required_cases'])) == len(contract['required_cases']) and type(contract['required_scopes']) is list and all(_text(item) for item in contract['required_scopes']) and len(set(contract['required_scopes'])) == len(contract['required_scopes']) and all(item in SCOPE_VALUES for item in contract['required_scopes']) and _text(contract['implementer']) and type(contract['dependency_accepted']) is bool and _hex(contract['raw_sha256'], (64,))):
        return (('INVALID_EVIDENCE_CONTRACT', 'schema'),)
    evidence_names = ('identity', 'cases', 'runner')
    if not _keys(evidence, evidence_names):
        return (('INVALID_EVIDENCE', 'schema'),)
    if not (_bindings(evidence['identity']) and type(evidence['cases']) is list and all(_keys(row, ('id', 'outcome')) and _text(row['id']) and type(row['outcome']) is str and row['outcome'] in ('pass', 'fail', 'skip', 'error', 'unknown') for row in evidence['cases']) and _keys(evidence['runner'], ('exit_code', 'raw_sha256')) and type(evidence['runner']['exit_code']) is int and _hex(evidence['runner']['raw_sha256'], (64,))):
        return (('INVALID_EVIDENCE', 'schema'),)
    if type(reviews) is not list:
        return (('INVALID_REVIEWS', 'schema'),)
    for row in reviews:
        if not (_keys(row, ('identity', 'reviewer', 'implementer', 'scopes', 'accepted')) and _bindings(row['identity']) and _text(row['reviewer']) and _text(row['implementer']) and type(row['scopes']) is list and all(_text(item) for item in row['scopes']) and len(set(row['scopes'])) == len(row['scopes']) and all(item in SCOPE_VALUES for item in row['scopes']) and type(row['accepted']) is bool):
            return (('INVALID_REVIEWS', 'schema'),)
    violations = []
    for key in IDENTITY_KEYS:
        if evidence['identity'][key] != contract['identity'][key]:
            violations.append(('IDENTITY', key))
    if contract['dependency_accepted'] is not True:
        violations.append(('DEPENDENCY', 'unaccepted'))
    if evidence['runner']['exit_code'] != 0:
        violations.append(('RUNNER', 'exit_code'))
    if evidence['runner']['raw_sha256'] != contract['raw_sha256']:
        violations.append(('RUNNER', 'raw_sha256'))
    required_cases = set(contract['required_cases'])
    seen_cases = set()
    for row in evidence['cases']:
        case_id = row['id']
        if case_id in seen_cases:
            violations.append(('DUPLICATE_CASE', case_id))
        else:
            seen_cases.add(case_id)
        if case_id not in required_cases:
            violations.append(('UNEXPECTED_CASE', case_id))
        if row['outcome'] != 'pass':
            violations.append(('CASE_OUTCOME', case_id))
    for case_id in required_cases:
        if case_id not in seen_cases:
            violations.append(('MISSING_CASE', case_id))
    seen_reviewers = set()
    granted_scopes = set()
    for row in reviews:
        reviewer = row['reviewer']
        if reviewer in seen_reviewers:
            violations.append(('DUPLICATE_REVIEWER', reviewer))
        else:
            seen_reviewers.add(reviewer)
        valid = True
        for key in IDENTITY_KEYS:
            if row['identity'][key] != contract['identity'][key]:
                violations.append(('REVIEW_IDENTITY', reviewer))
                valid = False
                break
        if row['implementer'] != contract['implementer']:
            violations.append(('REVIEW_IMPLEMENTER', reviewer))
            valid = False
        if reviewer == contract['implementer'] or reviewer == row['implementer']:
            violations.append(('REVIEW_INDEPENDENCE', reviewer))
            valid = False
        if row['accepted'] is not True:
            violations.append(('REVIEW_REJECTED', reviewer))
            valid = False
        if valid:
            for scope in row['scopes']:
                granted_scopes.add(scope)
    for scope in contract['required_scopes']:
        if scope not in granted_scopes:
            violations.append(('MISSING_REVIEW', scope))
    return tuple(sorted(set(violations)))


def publication_violations(operation, claims, accepted_identity):
    operation_names = ('kind', 'destinations', 'refs', 'payload_sha256', 'claims_sha256', 'authority')
    if not _keys(operation, operation_names):
        return (('INVALID_OPERATION', 'schema'),)
    if not (type(operation['kind']) is str and operation['kind'] in ('git_push', 'github_write', 'artifact_publish') and type(operation['destinations']) is list and len(operation['destinations']) > 0 and all(_text(item) for item in operation['destinations']) and len(set(operation['destinations'])) == len(operation['destinations']) and type(operation['refs']) is list and _hex(operation['payload_sha256'], (64,)) and _hex(operation['claims_sha256'], (64,)) and _text(operation['authority'])):
        return (('INVALID_OPERATION', 'schema'),)
    seen_remote = set()
    for row in operation['refs']:
        if not (_keys(row, ('local_ref', 'local_sha', 'remote_ref', 'remote_sha')) and _text(row['local_ref']) and _hex(row['local_sha'], (40, 64)) and _text(row['remote_ref']) and _hex(row['remote_sha'], (40, 64)) and len(row['local_sha']) == len(row['remote_sha'])):
            return (('INVALID_OPERATION', 'schema'),)
        if row['remote_ref'] in seen_remote:
            return (('INVALID_OPERATION', 'schema'),)
        seen_remote.add(row['remote_ref'])
    if operation['kind'] == 'git_push' and len(operation['refs']) < 1:
        return (('INVALID_OPERATION', 'schema'),)
    if operation['kind'] != 'git_push' and len(operation['refs']) != 0:
        return (('INVALID_OPERATION', 'schema'),)
    accepted_names = ('kind', 'destinations', 'refs', 'payload_sha256', 'claims_sha256', 'authority')
    if not _keys(accepted_identity, accepted_names):
        return (('INVALID_ACCEPTED', 'schema'),)
    if not (type(accepted_identity['kind']) is str and accepted_identity['kind'] in ('git_push', 'github_write', 'artifact_publish') and type(accepted_identity['destinations']) is list and len(accepted_identity['destinations']) > 0 and all(_text(item) for item in accepted_identity['destinations']) and len(set(accepted_identity['destinations'])) == len(accepted_identity['destinations']) and type(accepted_identity['refs']) is list and _hex(accepted_identity['payload_sha256'], (64,)) and _hex(accepted_identity['claims_sha256'], (64,)) and _text(accepted_identity['authority'])):
        return (('INVALID_ACCEPTED', 'schema'),)
    seen_accepted_remote = set()
    for row in accepted_identity['refs']:
        if not (_keys(row, ('local_ref', 'local_sha', 'remote_ref', 'remote_sha')) and _text(row['local_ref']) and _hex(row['local_sha'], (40, 64)) and _text(row['remote_ref']) and _hex(row['remote_sha'], (40, 64)) and len(row['local_sha']) == len(row['remote_sha'])):
            return (('INVALID_ACCEPTED', 'schema'),)
        if row['remote_ref'] in seen_accepted_remote:
            return (('INVALID_ACCEPTED', 'schema'),)
        seen_accepted_remote.add(row['remote_ref'])
    if accepted_identity['kind'] == 'git_push' and len(accepted_identity['refs']) < 1:
        return (('INVALID_ACCEPTED', 'schema'),)
    if accepted_identity['kind'] != 'git_push' and len(accepted_identity['refs']) != 0:
        return (('INVALID_ACCEPTED', 'schema'),)
    if not (_keys(claims, ('text_sha256', 'reviewed_sha256', 'accepted')) and _hex(claims['text_sha256'], (64,)) and _hex(claims['reviewed_sha256'], (64,)) and type(claims['accepted']) is bool):
        return (('INVALID_CLAIMS', 'schema'),)
    violations = []
    for key in operation_names:
        if operation[key] != accepted_identity[key]:
            violations.append(('OPERATION', key))
    if claims['accepted'] is not True:
        violations.append(('CLAIMS_REVIEW', 'claims'))
    if claims['text_sha256'] != operation['claims_sha256'] or claims['reviewed_sha256'] != operation['claims_sha256']:
        violations.append(('CLAIMS_BINDING', 'claims'))
    return tuple(sorted(set(violations)))
