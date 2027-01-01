from collections import Counter
from git_line_order import load
from ideal import ideal_comparisons
from context import ideal_suite,contextual,Copy
from refine import refine,Transport
from math import prod
ids,_,regular,_,source=load()
print(ids[-1],source)
C=Counter()
groups=[]
def emit(p,s,values):
    chunks=[]
    off=0
    for i,w,v in p:
        chunks.append(values[off+w:off+w+v] if i in s else values[off:off+w])
        off+=w+v
    return b''.join(chunks)
for j,(path,versions) in enumerate(sorted(regular.items())):
    if len(versions)<2:continue
    events=[((j,b),s,t) for (_,s),(b,t) in zip(versions,versions[1:])]
    keys=[i for i,s,t in events]
    deps=list(zip(keys[1:],keys))
    p=[(i,len(s),len(t)) for i,s,t in events]
    q=[(i,0,len(t)) for i,s,t in events]+[(i,len(s),0) for i,s,t in events]
    u=ideal_suite(keys,deps)
    assert len(u)==len(events)+1
    h=contextual(p,q,u)
    assert isinstance(h,Copy)
    raw=b''.join(s+t for i,s,t in events)
    # materialize span copies directly for bytes
    out=b''.join(raw[a:a+w] for a,b,w in h.spans)
    assert out==b''.join(t for i,s,t in events)+b''.join(s for i,s,t in events)
    tests=ideal_comparisons(p,q,deps,work=C)
    C['probes']+=len(tests)
    for v in u:
        result=emit(p,v,raw)
        assert result==emit(q,v,out)
        C['compared']+=len(result)
        if v in tests:C['suite_bytes']+=len(result)
    C.update(files=1,events=len(keys),spans=len(h.spans),slots=h.size,
             legal=len(u),unrestricted=isinstance(refine(p,q),Transport))
    if len(keys)>1:
        # Reverse applied entries.
        broken=q[:len(keys)][::-1]+q[len(keys):]
        C['negative']+=1
        tests=ideal_comparisons(p,broken,deps)
        changed=any(emit(p,s,raw)!=emit(broken,s,b''.join(t for i,s,t in reversed(events))+b''.join(s for i,s,t in events)) for s in tests)
        assert changed==any(emit(p,s,raw)!=emit(broken,s,b''.join(t for i,s,t in reversed(events))+b''.join(s for i,s,t in events)) for s in u)
        C.update(negative_fixed=changed,negative_probes=len(tests))
        C['caught']+=not isinstance(contextual(p,broken,u),Copy)
    groups.append((p,q,keys,deps))
print(C)
D=Counter()
for j in range(0,len(groups),6):
    part=groups[j:j+6]
    a,b,keys,deps=map(lambda col:sum(col,[]),zip(*part))
    u=ideal_suite(keys,deps)
    h=contextual(a,b,u)
    assert isinstance(h,Copy)
    tests=ideal_comparisons(a,b,deps,work=D)
    D['probes']+=len(tests)
    D.update(products=1,tests=len(u),possible=prod(len(t[2])+1 for t in part),spans=len(h.spans))
print(D)
