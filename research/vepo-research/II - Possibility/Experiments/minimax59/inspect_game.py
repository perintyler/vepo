from run import *
d,W=plan(set(),set())
print('choices')
for p in sorted(dom):
    row=[k for k in order if k[0]==p]
    if not row: continue
    profile=defaultdict(list)
    for _,b in sorted(row):
        prof=tuple(i for i,box in enumerate(boxes) if dict(box).get(p,0)&b)
        profile[prof].append((b,costs[p][b.bit_length()-1],int(bool(d[p]&b))))
    print(p,d[p].bit_count(),list(profile.values()))
for dead in [{('crates/vepo-git/src/lib.rs',1)},{('crates/vepo-git/src/lib.rs',1),('crates/vepo-git/src/lib.rs',4)}]:
    m,other=plan(set(),dead)
    print('difference',sorted(set(W)-set(other)),sorted(set(other)-set(W)))
