"""Trusted exact-Git/literal-byte projection; no publication or credentials.

AST locates full qualified structures. Hashes use the original byte lines, not
AST equivalence. Frozen literal edits alone may reconstruct permitted regions.
The caller must obtain the contract/policy from independently accepted inputs.
"""
import ast
import hashlib
from pathlib import PurePosixPath
import subprocess


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _nodes(raw):
    lines=raw.splitlines(keepends=True)
    tree=ast.parse(raw)
    found={}
    def visit(body,prefix=''):
        for node in body:
            if isinstance(node,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)):
                name=prefix+node.name
                if name in found:
                    raise ValueError('Ambiguous qualified source symbol: '+name)
                found[name]=node
                if isinstance(node,ast.ClassDef):visit(node.body,name+'.')
    visit(tree.body)
    return lines,tree,found


def symbol_bytes(raw,qualified):
    lines,tree,found=_nodes(raw)
    node=found.get(qualified)
    return None if node is None else b''.join(lines[node.lineno-1:node.end_lineno])


def structure_hashes(raw):
    lines,tree,found=_nodes(raw)
    result={name:_sha(b''.join(lines[node.lineno-1:node.end_lineno])) for name,node in found.items()}
    # Account for imports, exports, module annotations and other top-level code.
    result['@module']=_sha(b''.join(b''.join(lines[node.lineno-1:node.end_lineno]) for node in tree.body if not isinstance(node,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef))))
    for name,node in found.items():
        if isinstance(node,ast.ClassDef):
            for item in node.body:
                if isinstance(item,(ast.Assign,ast.AnnAssign)):
                    targets=item.targets if isinstance(item,ast.Assign) else [item.target]
                    names=sorted({part.id for target in targets for part in ast.walk(target) if isinstance(part,ast.Name) and isinstance(part.ctx,ast.Store)})
                    for field in names:
                        key=name+'.field:'+field
                        if key in result:raise ValueError('Duplicate field definition: '+key)
                        result[key]=_sha(b''.join(lines[item.lineno-1:item.end_lineno]))
    return result


def reconstruct(baseline,candidate,edits):
    if type(edits) is not list:raise ValueError('Invalid literal edit list')
    checked=[]
    for row in edits:
        if type(row) is not dict or set(row)!={'offset','old','new'} or type(row['offset']) is not int or type(row['old']) is not str or type(row['new']) is not str:
            raise ValueError('Invalid literal edit record')
        start=row['offset'];old=row['old'].encode();new=row['new'].encode()
        if start<0 or start+len(old)>len(baseline) or baseline[start:start+len(old)]!=old:
            raise ValueError('Literal edit does not match pristine baseline')
        checked.append((start,old,new))
    checked.sort(key=lambda row:row[0])
    for previous,current in zip(checked,checked[1:]):
        if current[0]<=previous[0] or current[0]<previous[0]+len(previous[1]):
            raise ValueError('Overlapping or ambiguous literal edits')
    shift=0;replacements=[]
    for offset,old,new in checked:
        start=offset+shift
        if candidate[start:start+len(new)]!=new:
            # Not a permitted span: retain bytes so whole-baseline hash fails.
            return candidate
        replacements.append((start,len(new),old));shift+=len(new)-len(old)
    restored=candidate
    for start,size,old in reversed(replacements):restored=restored[:start]+old+restored[start+size:]
    return restored


def _git(repo,*args):
    return subprocess.run(['git',*args],cwd=repo,capture_output=True,check=True).stdout


def _tree(repo,revision):
    result={}
    for record in _git(repo,'ls-tree','-r','-z','--full-tree',revision).split(b'\0'):
        if not record:continue
        metadata,name=record.split(b'\t',1);mode,kind,oid=metadata.decode().split();name=name.decode()
        path=PurePosixPath(name)
        if '.private' in path.parts:continue
        if path.is_absolute() or '..' in path.parts or '\\' in name:raise ValueError('Unsafe Git object path')
        result[name]=(mode,kind,oid)
    return result


def collect_source(repo,baseline,candidate,contract,policy):
    if type(policy) is not dict or set(policy)!={'production_roots','patches'} or type(policy['production_roots']) is not list or not policy['production_roots'] or not all(type(root) is str and root and root.endswith('/') and not PurePosixPath(root).is_absolute() and '..' not in PurePosixPath(root).parts and '.private' not in PurePosixPath(root).parts for root in policy['production_roots']) or type(policy['patches']) is not dict:
        raise ValueError('Invalid trusted source policy')
    baseline=_git(repo,'rev-parse','--verify','--end-of-options',baseline+'^{commit}').decode().strip()
    candidate=_git(repo,'rev-parse','--verify','--end-of-options',candidate+'^{commit}').decode().strip()
    base_files=_tree(repo,baseline);candidate_files=_tree(repo,candidate)
    def read(revision,files,path):
        if path not in files:return None
        mode,kind,oid=files[path]
        if kind!='blob' or mode not in ('100644','100755'):raise ValueError('Non-regular production source')
        return _git(repo,'cat-file','blob',oid)
    changed=sorted(path for path in base_files.keys()|candidate_files.keys() if base_files.get(path)!=candidate_files.get(path))
    symbols=[]
    for path in changed:
        if path.endswith('.py') and any(path.startswith(root) for root in policy['production_roots']):
            before=read(baseline,base_files,path);after=read(candidate,candidate_files,path)
            one=structure_hashes(before) if before is not None else {}
            two=structure_hashes(after) if after is not None else {}
            symbols.extend(path+'::'+name for name in sorted(one.keys()|two.keys()) if one.get(name)!=two.get(name))
    protected=[]
    for row in contract['protected']:
        path,qualified=row['id'].split('::',1)
        base=read(baseline,base_files,path)
        original=symbol_bytes(base,qualified) if base is not None else None
        if original is None or _sha(original)!=row['sha256']:raise ValueError('Protected expectation differs from pristine baseline')
        raw=read(candidate,candidate_files,path)
        value=symbol_bytes(raw,qualified) if raw is not None else None
        if value is not None:protected.append({'id':row['id'],'sha256':_sha(value)})
    reconstructed=[]
    for row in contract['reconstructed']:
        path=row['id'];base=read(baseline,base_files,path);raw=read(candidate,candidate_files,path)
        if base is None or _sha(base)!=row['sha256']:raise ValueError('Reconstruction expectation differs from pristine baseline')
        if raw is not None:reconstructed.append({'id':path,'sha256':_sha(reconstruct(base,raw,policy['patches'].get(path,[])))})
    identity=dict(contract['identity'])
    identity.update(baseline=baseline,candidate=_git(repo,'rev-parse',candidate+'^{tree}').decode().strip())
    return {'identity':identity,'changed_paths':changed,'changed_symbols':sorted(symbols),'protected':protected,'reconstructed':reconstructed}
