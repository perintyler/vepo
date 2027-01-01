"""Summarize Git path changes by opaque identities, without reading file contents."""
import subprocess as sp, json, collections
from pathlib import Path
d=Path(__file__).resolve().parent
def get(*args):return sp.check_output(['git',*args],text=True).strip()
def arc(name,f):return d.parent/('2026-12-16-'+name)/f
def read(n,f):return json.loads(arc(n,f).read_text())
def diff(base,h):
    result={}
    for line in get('diff','--raw','--no-abbrev','--no-renames','--no-ext-diff','--no-textconv',base,h).splitlines():
        meta,path=line.split('\t')
        result[path]=meta
    return result
runs=[r.split() for r in arc('prevent-review-overload','runs.tsv').read_text().splitlines()]
roots=read('26126-bugbot','roots.json')
routes={r['id']:r for r in read('core-26126','routing.json')}
g=read('auto-decomposition','main-inputs.json')
head,master=g['head'],g['base']
chain=get('rev-list','--first-parent','--max-count=150',head).splitlines()
assert len(runs)==57 and len(roots)==43
positions=[chain.index(c) for c,_,_ in runs]
assert sorted(positions,reverse=True)==positions
frames=[]
pathnum={}; ver={}
def ident(p):
    if p not in pathnum:pathnum[p]=len(pathnum)
    return pathnum[p]
for c,t,_ in runs:
    base=get('merge-base',c,master)
    patches=diff(base,c)
    files={}
    for p,m in sorted(patches.items()):
        if m not in ver: ver[m]=len(ver)
        files[ident(p)]=ver[m]
    frames.append(dict(sha=c,time=t,base=base,files=files))
assert set(patches)==set(g['files'])
for k,f in g['files'].items():assert f==patches[k][1:].split()
index={h:i for i,(h,_,_) in enumerate(runs)}
targets=[]
for r in roots:
    i=index[r['rev']]
    key=pathnum[routes[r['id']]['path']]
    assert key in frames[i]['files']
    assert frames[i]['time']<=r['time']
    targets.append([r['id'],i,key])
links={tuple(sorted((pathnum[a],pathnum[b]))) for a,_,b,_,side,_ in g['refs'] if side=='+'}
pairs={tuple(sorted((pathnum[a],pathnum[b]))) for a,b in g['matching']}
# Keep test flags for the Git baseline. File IDs follow first occurrence then alphabetical path.
data=dict(frames=frames,targets=targets,refs=sorted(links),pairs=sorted(pairs),
          tests=[i for p,i in pathnum.items() if p.startswith(('test/','spec/')) or '/__tests__/' in p])
# Derive caller-visible groups from observed paths using filename stems. No source inspected.
def stem(p):
    import re
    return re.sub(r'(?:[._](?:integration_)?(?:spec|test))?$','',Path(p).stem).lower()
stems={}
for path,i in pathnum.items():
    stems.setdefault(stem(path),[]).append(i)
data['stem_groups']=[g for g in stems.values() if len(g)>1]
plan=read('core-26126','plan.json')
data['slices']={pathnum[x['path']]:x['owners'] for x in plan['paths']}
(d/'frames.json').write_text(json.dumps(data,indent=1)+'\n')
print(len(frames),len(targets),len(pathnum))
