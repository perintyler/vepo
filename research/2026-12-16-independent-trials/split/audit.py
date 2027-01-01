"""Deterministic extraction. Run from any Git repository containing BASE, no index required."""
from pathlib import Path
import hashlib, difflib, json, os, re, subprocess, tempfile, sys, tarfile

D = Path(__file__).resolve().parent
B = '6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b'
raw = (D/'candidate.patch').read_bytes()
assert hashlib.sha256(raw).hexdigest() == '59f214d69d03e5d8e5cb1f36b5d7021a045299881203c5aab121bd648d08fb28'
assert hashlib.sha256((D/'PLAN.md').read_bytes()).hexdigest() == '459a244c7ac997c35f26fdf9c3cea351f89711a5bacfbfd7db7276b321e1690b'
def git(*args):
    return subprocess.check_output(['git', *args])

def object_id(kind, data):
    return hashlib.sha1(f'{kind} {len(data)}\0'.encode()+data).hexdigest()
def tree(files):
    # No Git writes. Reconstruct tree objects, including untouched entries, in memory.
    nodes = {}
    for name, pair in files.items():
        node = nodes
        *parts, leaf = name.split('/')
        for part in parts:
            node = node.setdefault(part, {})
        node[leaf] = pair
    def visit(node):
        payload = b''
        for key in sorted(node, key=lambda k:(k + ('/' if isinstance(node[k],dict) else '')).encode()):
            value = node[key]
            mode, oid = ('40000', visit(value)) if isinstance(value,dict) else value
            payload += f'{mode} {key}\0'.encode() + bytes.fromhex(oid)
        return object_id('tree', payload)
    return visit(nodes)

base = {}
for entry in git('ls-tree','-rz',B).split(b'\0')[:-1]:
    meta,path=entry.decode().split('\t',1)
    mode,kind,oid=meta.split()
    base[path]=(mode,oid)
assert tree(base) == git('rev-parse', B+'^{tree}').decode().strip()
scope = ['Cargo.toml','Cargo.lock','crates','scripts/vepo-codex','README.md','docs','vepo.toml']
def in_scope(path):
    return any(path == src or path.startswith(src+'/') for src in scope)

# Each changed line is tagged once, including the few mixed hunks.
def tag(path, start, newno, line):
    if 'publication_race' in path: return 'T'
    if path.endswith('workspace_mgr.rs'):
        if start in (1341,1529) or (start==1353 and 1354<=newno<=1356): return 'W'
        return 'A'
    if 'vepo-core/' in path: return 'P'
    if 'vepo-direct/' in path: return 'P' if start >= 3448 else 'N'
    if path.endswith(('reconcile.rs','reconcile/source.rs')): return 'S'
    if 'vepo-project/' in path or path.endswith('lease.rs'): return 'N'
    if path.endswith('rebase_links.rs'): return 'X'
    if path.endswith('verification_boundary.rs'):
        if (newno<=98 and newno!=5) or newno==111: return 'H'
        if newno <= 112 or 216<=newno<=240 or 262<=newno<=269 or 296<=newno<=312: return 'F'
        if 473<=newno<=475: return 'X'
        if 113<=newno<=124 or 270<=newno<=295 or newno>=476: return 'N'
        return 'D'
    if path.endswith(('capture_save.rs','warm_pool.rs')): return 'N'
    if path.endswith('main.rs'):
        if start == 7926: return 'R'
        if start == 3676: return 'N'
        if start in (18,699,846,873,1480,5400,5770,5806,5963) or 6361<=start<=6559: return 'F'
        if start == 5451 and ('print_diagnostic' in line or 'println!' in line): return 'F'
        if 'final_verified' in line: return 'F'
        return 'D'
    if 'vepo-mcp/' in path: return 'F' if start == 579 or 'publication_eligible' in line else 'D'
    if path.endswith('INTERFACE_SPEC.md'):
        if start == 314 and newno in (323,324): return 'R'
        return 'D' if start==266 else 'F'
    if path == 'README.md':
        if 'tests each combination in a fresh directory' in line: return 'D'
        if start==175 and 'FAQ' not in line and 'Git history' not in line and 'publish.' not in line: return 'D'
        return 'F'
    if path.endswith(('CLAUDE_CODE.md','CODEX.md','e2e.rs','qa_pipelines.rs')): return 'F'
    if path.endswith('verify_engine.rs'): return 'D'
    raise ValueError(path)

before, streams = {}, {}
for block in raw.decode().split('diff --git ')[1:]:
    path = block.split()[0][2:]
    assert in_scope(path) and path not in streams
    old = git('cat-file','blob',B+':'+path) if path in base else b''
    if path in base:
        assert base[path] == ('100644',object_id('blob',old))
        before[path]=old
    source=old.decode().splitlines(True)
    ops=streams[path]=[]
    cursor=0
    for part in re.split(r'(?m)^@@ ',block)[1:]:
        header,*body=part.splitlines(True)
        start,newno=map(int,re.match(r'-(\d+)(?:,\d+)? \+(\d+)',header).groups())
        while cursor<start-1:
            ops.append((' ','',source[cursor]))
            cursor+=1
        for line in body:
            kind,content=line[0],line[1:]
            assert kind in ' +-'
            unit=tag(path,start,newno,line) if kind!=' ' else ''
            ops.append((kind,unit,content))
            if kind!='+':
                assert source[cursor] == content
                cursor+=1
            if kind!='-': newno+=1
    ops.extend((' ','',s) for s in source[cursor:])

def select(units):
    if 'F' in units: units+='H'
    if 'R' in units: units+='X'
    files={}
    for path,ops in streams.items():
        data=''.join(txt for mark,u,txt in ops if mark==' ' or (mark=='+') == (u in units)).encode()
        if data: files[path]=data
    return files

def diff(prev,next_):
    lines=[]
    for path in sorted(next_):
        a=prev.get(path,b'')
        b=next_[path]
        if a==b: continue
        lines.append(f'diff --git a/{path} b/{path}\n')
        if not a: lines.append('new file mode 100644\n')
        left=object_id('blob',a) if a else '0'*40
        lines.append(f'index {left}..{object_id("blob",b)}'+(' 100644' if a else '')+'\n')
        lines.extend(difflib.unified_diff(a.decode().splitlines(True), b.decode().splitlines(True),
                     'a/'+path if a else '/dev/null', 'b/'+path))
    return ''.join(lines).encode()

write = '--write' in sys.argv
def record(path, data):
    file=D/path
    if write:
        file.parent.mkdir(parents=True,exist_ok=True)
        file.write_bytes(data)
    assert file.read_bytes()==data, path

# Independent checks apply actual patches, with no index or object writes.
def verify(patches, desired):
    with tempfile.TemporaryDirectory() as temp:
        root=Path(temp)
        for path,data in before.items():
            f=root/path
            f.parent.mkdir(parents=True,exist_ok=True)
            f.write_bytes(data)
        for data in patches:
            subprocess.run(['git','apply','--whitespace=error','-'],input=data,check=True,cwd=temp)
        actual={p.relative_to(root).as_posix():p.read_bytes() for p in root.rglob('*') if p.is_file()}
        assert actual == desired
        for path in actual:
            assert not (root/path).is_symlink() and not (root/path).stat().st_mode & 0o111

assert select('')==before
all_units='FTAWPSNDR'
verify([raw],select(all_units))
parts={}
for label,start,add in [
    ('01-F','','F'), ('02-W','','TAW'), ('03-P','','P'), ('04-V','FP','SND'), ('05-R','FPSND','R'),
    ('alt/noLock','','TA'), ('alt/T','','T'), ('alt/S','','S'), ('alt/R-early','FS','R'),
    ('alt/R-solo','','HSR'), ('alt/F-after-R','HSR','F'), ('alt/V-after-R','FPSR','ND'),
    ('alt/R-tests','','HX'), ('review/N','FP','SN'),('review/D','FPSN','D')
]:
    data=diff(select(start),select(start+add))
    record('patches/'+label+'.patch',data)
    parts[label]=data

manifest={}
for name,units,chain in [
    ('B','',''),('F','F','01-F'),('W','TAW','02-W'), ('P','P','03-P'),
    ('noLock','TA','alt/noLock'), ('T','T','alt/T'), ('V','FPSND','01-F 03-P 04-V'),
    ('noP','FSND','01-F 04-V'),('early','FSR','01-F alt/S alt/R-early'),
    ('R','FPSNDR','01-F 03-P 04-V 05-R'), ('full',all_units,'01-F 02-W 03-P 04-V 05-R'),
    ('solo','HSR','alt/R-solo'), ('oldRebase','HX','alt/R-tests'),
    ('soloF','FSR','alt/R-solo alt/F-after-R'),
    ('alternate',all_units,'alt/R-solo alt/F-after-R 03-P 02-W alt/V-after-R'),
    ('review',all_units,'03-P 01-F review/N review/D 05-R 02-W')
]:
    files=select(units)
    verify([parts[i] for i in chain.split()], files)
    ids=dict(base)
    ids.update({p:('100644',object_id('blob',d)) for p,d in files.items()})
    selected={p:list(pair) for p,pair in ids.items() if in_scope(p)}
    manifest[name]=dict(tree=tree(ids),chain=chain.split(),sources=selected)
    print(name,tree(ids))
record('trees.json', (json.dumps(manifest, sort_keys=True,indent=1)+'\n').encode())
record('patches.sha256',''.join(f'{hashlib.sha256(data).hexdigest()}  patches/{name}.patch\n'
                                for name,data in parts.items()).encode())
if '--archive' in sys.argv:
    filename=sys.argv[sys.argv.index('--archive')+1]
    with open(filename,'xb') as archive:
        subprocess.run(['git','archive','--format=tar.gz',B,'--',*scope],stdout=archive,check=True)
