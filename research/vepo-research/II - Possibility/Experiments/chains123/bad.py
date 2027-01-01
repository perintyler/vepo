from paths import *

def cubes(f,L,m,w):
    bag=Counter()
    budget=f.total-L-1
    for i,rows in enumerate([f.old,f.new]):
        for a,v in rows.items():
            if i and a&~m:continue
            if a&m:bag[a&m,i]+=v
            else:budget-=v
    def branch(bag,budget,on,off):
        w['nodes']+=1
        if w['nodes']>1000000:raise OverflowError('nodes')
        if budget<0:return
        charge(w,len(bag))
        if sum(bag.values())<=budget:
            yield on,off
            return
        unary=Counter()
        for (q,i),v in bag.items():
            if not q&(q-1):unary[q,i]=v
        lower=sum(min(v,unary[q,1]) for (q,i),v in unary.items() if i==0)
        if lower>budget:return
        scores=Counter()
        for (q,i),v in bag.items():
            charge(w,q.bit_count())
            for j in bits(q):scores[j]+=v if q&(q-1) else 4*v
        b=max(scores,key=lambda b:(scores[b],-b))
        for i in (0,1):
            cost=unary[b,i]
            if cost+lower-min(unary[b,0],unary[b,1])>budget:continue
            reduced=Counter()
            charge(w,len(bag))
            for (q,j),v in bag.items():
                if not q&b:reduced[q,j]+=v
                elif q!=b and i==j:reduced[q^b,j]+=v
            yield from branch(reduced,budget-cost,on|b*i,off|b*(1-i))
    return list(branch(bag,budget,0,0))

def data(tag,w):
    f,p,L=get(tag)
    for b,rel,c in boundary(f,plan(tag),L,w):
        lo,avoid,*_=rel
        for i,d in enumerate(orientations(f)):
            xmax=(f.U^avoid) if not i else (f.U^(lo|b))
            if exact(d,L,0,xmax,w):continue
            yield b,i,xmax,cubes(d,L,xmax,w)
if __name__=='__main__':
    for tag in ['513','604','615','021','216','402','192']:
        w=Counter()
        try:
            for b,i,x,rows in data(tag,w):
                print(tag,b.bit_length(),i,x.bit_count(),len(rows),sum(1<<(x&~(a|c)).bit_count() for a,c in rows),min(a.bit_count() for a,c in rows),w,flush=True)
        except OverflowError as e:print(tag,'cap',e,w)
