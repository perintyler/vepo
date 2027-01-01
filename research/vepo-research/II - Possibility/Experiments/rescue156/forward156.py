from reduce156 import *
from atomic_groups import Groups
import ideal
def verify():
    W=json.loads((E/'weights.json').read_bytes())
    files={t:f for t,f,_ in corpus()}
    for tag,g,h,row,r,T in weighted_cases():
        w=Work()
        if tag.startswith('216'):
            seq=[]
            def record(g,path):
                seq.extend(reversed([a^b for a,b in zip(path,path[1:])]))
                return evaluate(g,path)
            with patch.object(ideal,'evaluate',record):
                peak,cost,*_=exact(g,r)
                assert peak==T
        else:
            cap,q=seed(g,row,T)
            with patch.object(branch,'boundaries',reduced),patch.object(branch,'separate',two):
                cost,seq=hybrid(g,h,T,w,cap,Proof(None))
            seq,_=sort(g,seq or q)
        z=curve(g,seq)
        assert g.legal(seq) and max(z)==T and sum(z)==cost
        f=files[tag.split('-')[0]]
        groups=Groups(r['paths'],r['rules'])
        assert groups.units==r['groups'] and groups.pred==g.pred
        a,b=[[m for m,v in zip(arr,W[tag],strict=True) for _ in range(v)] for arr in [f.a,f.b]]
        assert groups.lift(a,b)==(g.a,g.b,h.a,h.b)
        order=[j.bit_length()-1 for j in seq]
        groups.realize(order,a,b,z)
        print(tag,T,cost,order)
if __name__=='__main__':verify()
