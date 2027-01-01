from modules202 import *
import json
for ring in (False,True):
    n,m=225,2
    adj,U=spec(n,m,ring)
    old,new=files(adj)
    mid={j for j in range(1,n+1) if j%2==0}
    allids=set(adj)
    def ids(groups):return {j for i in groups for j in U[i]}
    half=ids({0}|mid)
    cases=[set(),allids,half,ids(set(range(n+2))),ids(set(range(n+3))),ids(mid),ids({n+1}),allids-{0}]
    with TemporaryDirectory() as tmp:
        root=Path(tmp)
        for step,t in enumerate(cases):
            ok=all(adj[i]<=t for i in t)
            for p,data in new.items():
                present=p=='lib.rs' or int(p[1:5]) in t
                (root/p).write_bytes(data if present else old[p])
            res=run(['rustc','--edition=2021','--crate-type=lib','--crate-name=fixture','--emit=metadata','--error-format=json','lib.rs'],cwd=root,stderr=PIPE,stdout=PIPE,timeout=30)
            diagnostics=[json.loads(l) for l in res.stderr.splitlines()]
            codes=Counter(d['code']['code'] for d in diagnostics if d.get('code'))
            print(ring,step,len(t),ok,res.returncode,codes,flush=True)
            assert (res.returncode==0)==ok
            assert (not codes if ok else set(codes)=={'E0425'})
            assert sum(p.stat().st_size for p in root.iterdir())<2**21
