from family import *
from real import triples,compile_family,direct
from line_edits import _lines
from test_synthesis import legal
import math,hashlib
flags=known()
models=json.loads((base/'native50'/'model.json').read_text())
filebest={'021':13209,'604':20605,'513':11225}
for name,a,b,t in triples():
    f=compile_family(a,b)
    check=direct(a,b)
    model=models[name]
    paths=model['paths']
    terms=dict(model['terms'])
    for arm in ('endpoints','observed','largest'):
        menus={}
        for p,(mask,_) in paths.items():
            obs={m:v for (n,q,m),(v,h) in flags.items() if n==name and q==p}
            menus[mask]=permitted(mask,obs,arm)
        root,w,work,c=compile_menu(len(f.gains),f.clauses,terms,menus)
        opt=min(root.poly)
        print(name,arm,'unrestricted',sum(v is None for v in menus.values()),w,work,c,flush=True)
        print('total',root.all,'bits',math.log2(root.all))
        print('at',opt,[(d,sum(v for k,v in root.poly.items() if k<=opt+d)) for d in (0,1,2,3,4,8,16,32)],flush=True)
        if arm=='endpoints': assert opt==filebest[name]
        else: assert opt==model['base'] and root.poly[opt]=={'021':256,'604':32,'513':8}[name]
        budget=Budget()
        for s in [opt,max(root.poly)]:
            k=read(root,s,root.poly[s]-1)
            out=f.materialize(k)
            assert legal(k,f.clauses) and check(out)
            assert sum(distance(_lines(out.get(p,b'')),_lines(t.get(p,b'')),budget) for p in sorted(out.keys()|t.keys()))==s
            modes=Counter()
            for p,(mask,_) in paths.items():
                x=mask&k
                if x in (0,mask):
                    assert out.get(p,b'')==(b if x else a).get(p,b'')
                    modes['end']+=1
                elif (name,p,x) in flags and flags[name,p,x][0]==0:
                    assert hashlib.sha256(out[p]).hexdigest()==flags[name,p,x][1]
                    modes['observed']+=1
                else:
                    assert any(flags.get((name,p,m),(0,None))[0]==1 for m in [0,mask])
                    modes['exempt']+=1
                assert menus[mask] is None or x in menus[mask]
            print('sample',s,modes,hex(k),flush=True)
