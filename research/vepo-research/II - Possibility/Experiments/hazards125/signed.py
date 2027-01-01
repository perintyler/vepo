from events import *
from math import prod,comb
def initial(d,word):
    out=[]
    for i,j in enumerate(word):
        u=d.event[j]
        for k,b in enumerate(word):
            u=d.op(int(i<k),u,b)
        out.append(u)
    return tuple(out)
def children(d,state,b):
    lo=[]
    hi=[]
    for u in state:
        if u>=2 and d.nodes[u][0]==b:
            _,l,h=d.nodes[u]
        else:l=h=u
        hi.append(h)
        lo.append(l)
    for j in range(len(state)+1):
        child=tuple(hi[:j]+lo[j:])
        if 0 not in child:yield j,child
def mass(d,word,n):
    s=initial(d,word)
    if 0 in s:return 0
    use=union(d.support[u] for u in s) if s else 0
    order=[j for j in d.order if j&use]
    r=len(word)
    w=d.w
    q=n+1
    places=[q**k for k in range(r)]+[0]
    table={s:{0:1}}
    for b in order:
        new={}
        for state,poly in table.items():
            for j,child in children(d,state,b):
                w.add('steps',len(poly),12000000)
                p=new.setdefault(child,{})
                off=places[j]
                for k,v in poly.items():
                    t=k+off
                    p[t]=p.get(t,0)+v
        table=new
        w.add('cells',sum(map(len,new.values())),2000000)
    val=0
    for key,v in table.get((1,)*r,{}).items():
        nums=[(key//p)%q for p in places[:-1]]
        val+=v*prod(factorial(i) for i in nums)*factorial(len(order)-sum(nums))
    return val*(factorial(n)//factorial(len(order)+r))
def solve(f,L,lo,x,d,method=mass,check=None):
    d.events()
    assert d.support[d.u]&~lo==0 and d.H&~lo==0
    n=lo.bit_count()
    totals=Counter()
    for word in sorted(d.words(),key=len):
        v=method(d,word,n)
        if check!=None:assert v==check[word]
        totals[len(word)]+=v
    f0=sum(v*(-1)**r for r,v in totals.items())
    print('hist',sorted(totals.items()),flush=True) if check==None else None
    s=(x^lo).bit_count()
    if check!=None:return f0
    return f0*sum(comb(s,i)*(factorial(n+i)//factorial(n))*factorial(f.n-n-i-1) for i in range(s+1))
def run(method,tags):
    for f,L,lo,x in tiny():
        d=Gates(f,L,x,Limited())
        oracle_counts=oracle(f,L,x)
        ans=solve(f,L,lo,x,d,method,oracle_counts)
        assert ans==sum((-1)**len(k)*v for k,v in oracle_counts.items())
    for tag in tags:
        f,L,lo,x=data(tag)
        w=Limited()
        try:
            d=Gates(f,L,x,w)
            ans=solve(f,L,lo,x,d,method)
            assert json.loads((base/'blocks121'/(tag+'exact.json')).read_bytes())[1]<=ans<=factorial(f.n)
            print(tag,ans,w,flush=True)
        except OverflowError as ex:print(tag,ex,w,flush=True)
        del d
        gc.collect()
if __name__=='__main__':run(mass,hard[:3])
