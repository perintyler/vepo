from corpus404 import *
import random,math

def exact(mask,c):
    hard=overlap(c)
    assert not hard&~mask
    easy=sorted(bits(mask^hard),key=lambda x:(-c[x],x))
    n=len(easy)
    h=hard.bit_count()
    states=(n+1)*(1<<h)
    transitions=n*(1<<h)+(n+1)*h*(1<<h)//2
    print("graph",h,n,states,transitions)
    if states>200000 or transitions>4000000 or len(c)*states>40000000:
        return None
    tail=[0]
    for x in easy:
        tail.append(tail[-1]|x)
    @cache
    def dp(left,i):
        if i==n and not left:
            return (0,0)
        paid=mask^left^(tail[-1]^tail[i])
        active=sum(w for r,w in c.items() if not r&paid)
        nxt=[(dp(left^x,i)[0],x) for x in bits(left)]
        if i<n:
            nxt.append((dp(left,i+1)[0],easy[i]))
        v,x=min(nxt)
        return (v+active,x)
    left,i,q=hard,0,[]
    optimum=dp(left,i)[0]
    assert dp.cache_info().currsize==states
    while i<n or left:
        x=dp(left,i)[1]
        q.append(x)
        if x&left:
            left^=x
        else:
            i+=1
    assert sorted(q)==list(bits(mask)) and score(c,q)==optimum
    dp.cache_clear()
    return tuple(q)

def compare(label,c,mask=MASK):
    print(label,sum(c.values()),"hits",sum(c.values())-c[0],"signatures",len(c),"miss cost",c[0]*mask.bit_count())
    qs=[tuple(bits(mask)),baseline(mask,c,False),baseline(mask,c,True),exact(mask,c)]
    print("scores",[score(c,q) if q else None for q in qs])
    if mask.bit_count()<=7:
        assert min(score(c,q) for q in permutations(bits(mask)))==score(c,qs[-1])
    return qs[-1]

def pred(names,x):
    if x==1:
        return 'p.is_empty()'
    n,pos=divmod(x.bit_length()-2,4)
    literal=names[n]
    return [f'p=="{literal}"',f'p.starts_with("{literal}/")',f'p.ends_with("/{literal}")',f'p.contains("/{literal}/")'][pos]
def order(names,q,i):
    assert sorted(q)==list(bits(MASK))
    return ('fn v%d(p:&str)->bool{\n'%i+' ||\n'.join(pred(names,x) for x in q)+'\n}\n').encode()
def validate(names,pre,qs,paths):
    out=pre+b''.join(order(names,q,i) for i,q in enumerate(qs))
    new=b','.join(b'v%d(&p)'%i for i in range(len(qs)))
    prog=out+MAIN.replace(b'm0::test(&p),m1::test(&p),m2::test(&p),m3::test(&p)',new)
    assert len(qs)<8
    res=run(compiler(),prog,paths)
    assert all(b==((1<<(1+len(qs)))-1 if atoms(names,p)&MASK else 0) for p,b in zip(paths,res,strict=True))
if __name__=="__main__":
    names,pre=assemble(sys.argv[1])
    print("permutations",math.factorial(MASK.bit_count()))
    orders=[]
    cases=set(basis(names))
    for label,p in profiles(sys.argv[1],names):
        cases.update(p)
        c=model(names,p)
        q=compare(label,c)
        if q:
            print("order",[x.bit_length()-1 for x in q])
            orders.append(q)
    validate(names,pre,orders,sorted(cases))
    compare("Sol",Counter({3:4,5:4,2:3,4:2}),7)
    r=random.Random(404)
    for k in range(1,8):
        c=Counter(r.randrange(1<<k) for _ in range(20))
        compare("random"+str(k),c,(1<<k)-1)
    compare("clique",Counter(a|b for a,b in combinations(bits(MASK),2)))
    compare("triples",model(names,Counter("/".join(t) for t in product(names+[""],repeat=3))))
