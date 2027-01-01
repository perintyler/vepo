"""Replay externally supplied assignments without importing the planner or its graph."""
from inputs import *
import json,sys,tempfile
from pathlib import Path

def tree(pin):
    return git('rev-parse',pin+'^{tree}').decode().strip()
def hash_blob(data,write=False):
    return git('hash-object',*(['-w'] if write else []),'--stdin',data=data).decode().strip()
def replay(base,head,sets,changes,route=None,mid=None):
    expected=raw(base,head)
    assert set(expected)==set(changes)
    paths=[p for group in sets for p in group]
    assert sorted(paths)==sorted(changes)
    with tempfile.TemporaryDirectory(dir=Path(os.environ['GIT_DIR']).parent) as td:
        os.environ['GIT_INDEX_FILE']=str(Path(td)/'idx')
        git('read-tree',base)
        steps=[]
        for i,group in enumerate(sets):
            rows=[]
            for path in sorted(set(group)|({route['path']} if route and route['dest']==i else set())):
                mode,oid=changes[path]
                if route and path==route['path'] and i==min(route['dest'],route['home']):oid=mid
                rows.append(f'{mode} {oid}\t{path}\0')
            git('update-index','-z','--index-info',data=''.join(rows).encode())
            steps.append(git('write-tree').decode().strip())
        assert steps[-1]==tree(head)
        assert git('diff-tree','-r','--no-renames','--name-only',steps[-1],head)==b''
        return steps

def compose(path,meta,spans,r):
    old,new=[content(path,oid).splitlines(keepends=True) for oid in meta[2:4]]
    a,b=r['regions']
    parts=[list(range(a,b)),[i for i in range(len(spans)) if not a<=i<b]]
    if r['dest']>r['home']:parts.reverse()
    def apply(src,indices,previous=()):
        result=list(src)
        for ix in reversed(indices):
            i,j,k,l=spans[ix]
            offset=sum((w-z)-(y-x) for t,(x,y,z,w) in enumerate(spans) if t in previous and t<ix)
            assert result[i+offset:j+offset]==old[i:j]
            result[i+offset:j+offset]=new[k:l]
        return result
    mids=[]
    for first,second in (parts,parts[::-1]):
        mid=apply(old,first)
        assert old!=mid!=new and apply(mid,second,first)==new
        mids.append(hash_blob(b''.join(mid),True))
    # Independent textual three-way check of the two disjoint edits.
    assert merge(b''.join(old),*[content(path,oid) for oid in mids])==b''.join(new)
    return dict(path=path,regions=[len(p) for p in parts],partial_blob_oids=mids,
                both_orders=True,clean_three_way=True,final=meta[3])

def merge(old,left,right):
    with tempfile.TemporaryDirectory(dir=Path(os.environ['GIT_DIR']).parent) as td:
        paths=[Path(td)/str(i) for i in range(3)]
        for path,data in zip(paths,[left,old,right]):path.write_bytes(data)
        return git('merge-file','-p',*map(str,paths))

def verify(out):
    r=json.loads((out/'candidate.json').read_text())
    m=json.loads((out/'main-inputs.json').read_text())
    files=raw(B,H)
    assert files==m['files'] and len(files)==176
    assert git('rev-parse',S+'^').decode().strip()==P
    assert git('merge-base',P,H).decode().strip()==B
    assert len(git('rev-list',B+'..'+H).splitlines())==116
    assert set(m['blocked']).isdisjoint(m['spans'])
    assert set(m['blocked'])==set(r['gate'])
    checks={}
    route=r['optional_split']['route']
    split=compose(route['path'],files[route['path']],m['spans'][route['path']],route)
    overlap=raw(B,P)
    changes={path:(meta[1],meta[3]) for path,meta in files.items()}
    rebased=changes.copy()
    merged={}
    for path in sorted(set(overlap)&set(files)):
        if opaque(path):raise ValueError('blocked overlap')
        before,after,old,head,kind=files[path]
        a,b,c,parent,status=overlap[path]
        assert a==b==before==after and c==old and kind==status=='M'
        data=merge(*[content(path,x) for x in [old,parent,head]])
        assert data!=content(path,head) and data!=content(path,parent)
        rebased[path]=(after,hash_blob(data,True))
        merged[path]=dict(base=old,head=head,parent=parent,combined=rebased[path][1])
    assert route['path'] not in merged
    checks.update(merged=merged,split=split,paths=len(files),opaque=len(m['blocked']))
    for tag,base,expected,d in [('review',B,H,changes),('squash',P,S,rebased)]:
        rec=dict(expected=tree(expected))
        rec['packets']=replay(base,expected,r['groups'],d)
        rec['optional_split']=replay(base,expected,r['groups'],d,route,split['partial_blob_oids'][0])
        for n,x in r['waves'].items():
            if not x:continue
            waves=x['waves']+[r['gate']]
            ids={p:i for i,g in enumerate(waves) for p in g}
            assert all(ids[a]<=ids[b] for a,b in m['precedence'])
            assert all(ids[a]==ids[b] for a,b in m['matching'])
            rec['waves_'+n]=replay(base,expected,waves,d)
        checks[tag]=rec
    second=json.loads((out/'second-runs.json').read_text())['static-4']
    checks['second']=replay(*OTHER,second['groups'],{p:(e[1],e[3]) for p,e in raw(*OTHER).items()})
    return checks

if __name__=='__main__':
    out=Path(sys.argv[1])
    result=verify(out)
    print(result['merged'],result['split'],result['review']['expected'],result['squash']['expected'])
    (out/'proof.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
