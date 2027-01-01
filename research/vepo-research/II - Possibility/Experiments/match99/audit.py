from match import *
from itertools import product,combinations
length,raw=json.loads((Path(sys.argv[1])/'match.json').read_bytes())
rows={int(i):v for i,v in raw.items()}
d,f,A,B,diff,H,checks,_=setup()
steps=0
for e,free in checks:
    span={0}
    for b in bits(e):
        steps+=len(span)
        assert steps<=20000000
        span.update([q^(rows[b]&free) for q in span])
    assert len(span)==1<<e.bit_count()
print('span entries',steps)
static=reduce(xor,(rows[b] for b in bits(M)))
assert not static&~S and (static|D)&diff==diff
assert length==4981996002116168838264600729642598400+2*28560872488395614252433408
print('width',length.bit_length())
# Small direct analogues, two shared base bits. A observes both. B always
# sees first and adaptively sees second. F is primary-only, M secondary-only.
cases=0
for active in range(4):
    for linear in [2,3]:
        anchors=set()
        extra=set()
        traces=set()
        def btrace(s,t):
            return (s if active>>(s&1)&1 else s&1,t if t&4 else t&1)
        for s in range(4):
            toggle=(s&linear).bit_count()%2
            for f in range(4):
                t=f|(((f.bit_count()+toggle)%2)<<2)
                anchors.add((s,f,t))
            for t in range(8):
                traces.add(btrace(s,t))
                if t&4 and active>>(s&1)&1 and t.bit_count()%2!=toggle:extra.add((s,0,t))
        assert {btrace(s,t) for s,f,t in anchors|extra}==traces
        # Independent exact dictionary via maximum matching of trace intersections.
        adj={b:set() for b in traces}
        for s,f,t in product(range(4),range(4),range(8)):
            adj[btrace(s,t)].add((s,f))
            cases+=1
        used={}
        def match(t,seen):
            for a in sorted(adj[t]-seen):
                if a in seen:continue
                seen.add(a)
                if a not in used or match(used[a],seen):
                    used[a]=t
                    return True
            return False
        found=sum(match(t,set()) for t in sorted(adj))
        assert len(anchors|extra)==16+len(adj)-found
print('tiny',cases)
