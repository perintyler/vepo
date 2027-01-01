from probe540 import *

def search(N,M,C,w):
    preferred={i:2*k>N for i,k in M.items() if 2*k!=N}
    weights={i:abs(N-2*M[i]) for i in preferred}
    tied=M.keys()-preferred.keys()
    best=sum(weights.values())+1
    answer=None
    mult=0
    def visit(x,R,cost,depth):
        nonlocal best,answer,mult
        w.charge('visit',1,400000)
        if depth>180:raise OverflowError('branch')
        while cost<=best:
            rows=[]
            units=set()
            for c in R:
                w.charge('scan',len(c))
                if any(x.get(abs(i))==(i>0) for i in c):continue
                r=tuple(i for i in c if abs(i) not in x)
                if not r:return
                if len(r)==1:units.add(r[0])
                else:rows.append(r)
            R=rows
            if not units:break
            for i in units:
                v=abs(i)
                if -i in units:return
                x[v]=i>0
                if v in preferred and preferred[v]!=x[v]:cost+=weights[v]
        if cost>best:return
        must=[]
        T=set()
        for c in R:
            if any(preferred.get(abs(i))==(i>0) for i in c):continue
            r=tuple(i for i in c if abs(i) in tied)
            if r:T.add(r)
            else:must.append(c)
        used=set()
        lb=cost
        for c in must:
            S=set(map(abs,c))
            if S & used:continue
            lb+=min(weights[i] for i in S)
            used.update(S)
        if lb>best:return
        if not must:
            free=tied-x.keys()
            graph={v:set() for v in free}
            for c in sorted(T):
                S=set(map(abs,c))
                for v in S:graph[v].update(S-{v})
            order,_=min_fill(graph,w)
            I=compile_index(free,sorted(T),order,w)
            if I[0]:
                if cost<best:
                    best=cost
                    mult=0
                    answer=preferred|x|address(I,0,w)
                mult+=I[0]
                return
            opts={abs(i) for c in R for i in c if abs(i) in preferred}
            if not opts:return
            v=min(opts)
        else:
            c=min(must,key=lambda c:(len(c),-min(weights[abs(i)] for i in c),c))
            v=min(map(abs,c),key=lambda i:(weights[i],i))
        for flip in (True,False):
            visit(x|{v:preferred[v]^flip},R,cost+flip*weights[v],depth+1)
    visit({},C,0,0)
    if answer:
        assert answer.keys()==M.keys()
        assert all(satisfies(c,answer) for c in C)
        assert sum(weights[i] for i,y in preferred.items() if answer[i]!=y)==best
    return best,mult,answer

def main():
    a=Attached(*map(read_snapshot,REFS))
    cuts=probe(a)
    assert cuts==[(-2006,2005)]
    N,M,L=load()
    w=Work()
    v,count,x=search(N,M,cuts+a.clauses,w)
    base=sum(min(k,N-k) for k in M.values())
    print('cost',v/N,(base+v)/N,count,[i for i,k in M.items() if 2*k!=N and (2*k>N)!=x[i]],dict(w))
    witness=lift(a.atlas,{i:x[i] for i in a.source},a.archive)
    image=observe(a.atlas.paths,a.atlas.materialize(witness),Work())
    print('map',fingerprint(image),len(image),sum(map(len,image.values())))
    run=native()
    print('batch',run('local',image,True))
    print('recursive',run('roots',image))
    k=a.rank(image)
    assert a.select(k)==(image,witness)
    print('ordinal',k)
if __name__=='__main__':main()
