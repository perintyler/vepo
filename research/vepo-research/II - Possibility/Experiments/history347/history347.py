from pairs347 import *
from attachment_check import SOURCE,modules
from item_family import segments,relation
from source_ordinal import quotient,injective
from splice_proof import discover,peel
from order_blocks import Work
from migration_check import require
from collections import defaultdict,Counter
import traceback
def test(old,new):
    w=Work()
    stage="segments"
    try:
        paths,V,B=segments(old,new,w)
        print("shape",len(paths),len(set(V)),len(V),w,flush=True)
        stage="root coverage"
        for state in (old,new):
            table=modules(state)
            require(set(table.values())=={p for p,b in state.items()if b and SOURCE.fullmatch(p)})
        stage="relation"
        C=relation(old,new,paths,B,w)
        print("formula",len(C),w["prefix_keys"],w["obligations"],flush=True)
        stage="injective"
        injective(B,len(V),w)
        stage="quotient"
        rep,R=quotient(set(range(1,len(V)+1)),C,w)
        L=defaultdict(set)
        for v,p in enumerate(V,1):L[rep[v]].add(p)
        peak=max(map(len,L.values()),default=0)
        heavy=max(L,key=lambda i:len(L[i]))
        print("lower",len(R),len(L),peak,heavy,sorted(L[heavy]),len(peel(set(L),R,w)),flush=True)
        if peak>8:return "refuted"
        stage="discovery"
        d=Work()
        tests=discover(L,R,d)
        print("proof",len(tests),d,flush=True)
        return "certified"
    except (OverflowError,ValueError)as e:
        t=traceback.extract_tb(e.__traceback__)
        print("unresolved",stage,type(e).__name__,str(e),[(Path(r.filename).name,r.lineno)for r in t],w,flush=True)
        return stage
if __name__=='__main__':
    stat=Counter()
    for a,b,old,new in pairs():
        label=test(old,new)
        stat[label]+=1;print("verdict",a,b,label,flush=True)
    print(stat)
