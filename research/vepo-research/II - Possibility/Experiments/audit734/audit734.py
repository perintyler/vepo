from ordinal733 import Codec,witness,Random,Work
from source_effects import reader,SourceSpace,Grounded,instance,decode,read,REFS,read_snapshot,audit_mask
from repair_rules import valid,labels
from pathlib import Path
import ast,json

def main():
    before,after=map(read_snapshot,REFS)
    path=Path("research/possibility/effect_example.json")
    with reader() as binary:
        problem=SourceSpace(before,after,binary)
        inventory=Grounded(problem,binary)
        mapping,V,B,F,D,K,_=instance(problem,inventory)
        x=decode(read(path),mapping,V)
        assert valid(x,B)
        args=x,B,F,D,K
        obs={i:q for i,(_,q,n) in enumerate(K)}
        ix=Codec(args)
        old=(Path(__file__).parent.parent/'moments729/scope.log').read_text().splitlines()[0]
        assert ix.t==ast.literal_eval(old[old.rindex('('):])
        print('control',mapping,REFS,ix.t,dict(ix.w))
        n,total,m,ties=ix.t
        rng=Random(734)
        query=[(False,n-1),(True,ties-1),(False,n//2)]+[(False,rng.randrange(n)) for _ in range(3)]
        images=set()
        for best,k in query:
            w=Work()
            _,d,fee=ix.walk(best,w,rank=k)
            assert ix.walk(best,w,delta=d)==(k,d,fee)
            bill,u,y,control=witness(*args,d,fee)
            mask={i for i in u if u[i]!=y[i]}
            assert valid(u,B) and valid(y,F)
            assert labels(x,obs)==labels(u,obs)==labels(y,obs)^d
            assert labels(x,D)==labels(y,D) and len(mask)==fee
            print("choice",best,k,len(d),bill,dict(w),control['scan'])
            try:
                audit=audit_mask(problem,inventory,u,F,D,K,mask,bill)
                audit['status']='selected'
                print("audit",json.dumps(audit,sort_keys=True))
                images.add(audit['source']['image'])
            except (OverflowError,ValueError,AssertionError) as e:
                print("failed",type(e).__name__,str(e))
                try:
                    _,report=problem.audit(inventory,y,expect_failure=True)
                    print("parse-failure",report["failed"])
                except (OverflowError,ValueError,AssertionError) as second:print("diagnostic",str(second))
        print("distinct",len(images))
if __name__=='__main__':main()
