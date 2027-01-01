from data156 import E,prev
from branch import *
from ideal import exact
from bridge import Bridge

def weighted_cases(only=True):
    W=json.loads((E/'weights.json').read_bytes())
    for tag,g,f,r in graphs145():
        for mode in ['client','log']:
            key=tag+'-'+mode
            row=prev[key]
            if only and 'exact' in row:continue
            w=W[key]
            a,b=[[m for m,v in zip(arr,w,strict=True) for _ in range(v)] for arr in [g.a,g.b]]
            obj=Problem(a,b,g.n,g.pred)
            T=row['exact'][0] if 'exact' in row else row['solver']['lower']
            yield key,obj,expand(obj),row,r,T
def assess():
    for tag,g,h,row,r,T in weighted_cases():
        print(tag,T,row['baseline'],cores(h),h.old.most_common(3),h.new.most_common(3),flush=True)
        if r['valid']<=100000:
            print('oracle',tag,exact(g,r),flush=True)
            continue
        try:
            w=Work()
            edges=list(boundaries(g,h,T,w))
            print('bounds',tag,len(edges),Counter((x.bit_count(),y.bit_count()) for x,j,y in edges).most_common(7))
            R=Costs(h.new,h.old,w)
            H,A=separate(h,T,w)
            proof=Proof(None)
            print('H',len(H))
            costs=[]
            for x,j,y in edges:
                right,s=proof.segment(R,0,y)
                left,_=proof.segment(A,0,x)
                costs.append(left+right+heavy(H,x))
            cap=min(row['baseline'][1],sum(row['solver']['incumbent']['misses']))
            print('basic',tag,min(costs),cap,sum(x<cap for x in costs),dict(w))
        except (OverflowError,AssertionError) as e:print('failed',tag,repr(e),dict(w))
if __name__=='__main__':assess()
