from menu473 import *
from weighted474 import minimum_entries as select

def dense(x,m):
    return sum(1<<j for j,b in enumerate(bits(m)) if x&b)
def digits(logic,v,m,tab,L):
    groups=components(logic[k][0]|logic[k][1] for k in bits(m))
    assert sum(groups)==v
    identity=0
    result=[]
    for p in groups:
        keymask=sum(k for k in bits(m) if p&(logic[k][0]|logic[k][1]))
        index={}
        L.charge("local",1<<p.bit_count(),2000000)
        code=[index.setdefault(tab[x]&keymask,len(index)) for x in sorted(subsets(p))]
        if len(index)==len(code):identity|=p
        else:result.append((p,len(index),code))
    if identity:result.insert(0,(identity,1<<identity.bit_count(),None))
    step=1
    expanded=[]
    for p,r,c in result:
        expanded.append((p,step,c))
        step*=r
    L.charge("codes",step,2000000)
    seq=[None]*step
    for x,k in tab.items():
        rank=0
        for p,w,c in expanded:
            L.charge("replay",1)
            u=dense(x,p)
            rank+=w*(u if c is None else c[u])
        assert 0<=rank<step and seq[rank] in (None,k)
        seq[rank]=k
    assert None not in seq and len(set(seq))==len(seq)
    return expanded,seq
def make(t,C,L):
    model=lift(t,C,L)
    model.rank=[]
    for row in model.details:
        model.rank.append([(byte,*digits(model.logic,v,m,tab,L)) for byte,v,m,tab in row])
    model.prices=[sum(len(seq) for _,parts,seq in row) for row in model.rank]
    return model

def stats(M,S):
    seqs=[]
    parts=[]
    for i in S:
        for _,dig,seq in M.rank[i]:
            seqs.append(seq)
            parts.extend(dig)
    sizes=[len(c)*(1 if max(c)<256 else 2) for p,w,c in parts if c]
    return (len(S),len(seqs),sum(map(len,seqs)),sum(sizes),len(sizes),len(parts),sum(p.bit_count() for p,w,c in parts),sum(entry_count(M,i) for i in S))

def main():
    W,L,A=Work(),Work(),Work()
    paths,D,stable,C,ts=data(sys.argv[1],W)
    models={}
    plans={}
    total=[]
    degree=Counter()
    steps=Counter()
    try:
        for n,t in ts.items():
            M=models[n]=make(t,C,L)
            S=plans[n]=select(M,A)
            z=stats(M,S)
            total.append(z)
            for i in S:
                for _,dig,seq in M.rank[i]:
                    for p,w,c in dig:
                        degree.update(bits(p))
                        steps[p.bit_count(),len(set(c)) if c else 0]+=1
            print("length",n,z,S,flush=True)
        verify(paths,D,stable,ts,models,plans,L)
        print("total",list(map(sum,zip(*total))))
        print("degrees",len(degree),max(degree.values()),sorted(degree.values(),reverse=True)[:5])
        print("digits",sorted(steps.items()))
    finally:print(dict(W),dict(L),dict(A))
if __name__=="__main__":main()
