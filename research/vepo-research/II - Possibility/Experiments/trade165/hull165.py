from trade165 import *
from fractions import Fraction
def support(rows):
    out=[]
    for h,c,_ in rows:
        lo=max([0]+[Fraction(c-v,h-u) for u,v,x in rows if u<h])
        hi=min([Fraction(v-c,u-h) for u,v,x in rows if u>h],default=None)
        if hi is None or lo<=hi:out.append((h,c))
    return out
def scalar(G,cubes,gains,base):
    _,R=normalize(G,cubes)
    mix=[(a,b) for a,b in R if a and b]
    assert len(mix)<=5
    flows=Flow()
    @cache
    def price(num,den):
        assert num>=0 and den>0
        # tie to more hits, never lose one unit in primary integer objective
        alpha=num*(len(cubes)+1)+1
        beta=den*(len(cubes)+1)
        g=[sum(gains[j.bit_length()-1] for j in bits(m))*beta for m in G.units]
        rules=[(-j.bit_length(),i.bit_length()) for j,p in G.pred.items() for i in bits(p)]
        for (a,b),v in R.items():
            if not a^b or a and b:continue
            g.append(alpha*v if a else -alpha*v)
            for j in bits(a|b):
                rules.append((-len(g),j.bit_length()) if a else (-j.bit_length(),len(g)))
        choices=[]
        for q in range(1<<len(mix)):
            on=union(mix[j.bit_length()-1][0] for j in bits(q))
            off=union(mix[j.bit_length()-1][1] for j in bits(q))
            if on&off:continue
            row=ranked(g,rules,on=on,off=off,work=flows)
            if not row:continue
            m=sum(G.units[j.bit_length()-1] for j in bits(row[0][1]&G.universe))
            h=count(cubes,m)
            c=base-sum(gains[j.bit_length()-1] for j in bits(m))
            choices.append((h*alpha-c*beta,h,c))
        return max(choices)[1:]
    def between(x,y):
        if x==y:return [x]
        a,b=x
        c,d=y
        h,v=price(d-b,c-a)
        if (h,v)==y:return [x,y]
        assert a<h<c
        return between(x,(h,v))[:-1]+between((h,v),y)
    vs=between(price(0,1),price(sum(map(abs,gains))+1,1))
    assert price.cache_info().currsize<=128
    return vs,flows,price.cache_info().currsize
def run():
    for t,G,c,g,b in read():
        w=Work()
        rows=frontier(G,c,g,b,w)
        vs,f,n=scalar(G,c,g,b)
        supported=support(rows)
        assert set(vs)<=set(supported)
        assert all((h,v) in vs or any((v-b1)*(h2-h1)==(h-h1)*(b2-b1) and h1<h<h2 for (h1,b1),(h2,b2) in zip(vs,vs[1:])) for h,v in supported)
        print(t,'supported',supported,'flow',vs,n,f)
    rng=Random(16501)
    probes=0
    for trial in range(144):
        n=2+trial%8
        clauses=[(-i,j) for i in range(1,n+1) for j in range(1,n+1) if i!=j and rng.randrange(12)==0]
        G=Groups(list(range(n)),clauses)
        c=[]
        for _ in range(10):
            x=rng.randrange(1<<n)
            y=rng.randrange(1<<n)
            c.append((x&y,x&~y))
        g=[rng.randrange(-5,6) for i in range(n)]
        real=set()
        for m in range(1<<n):
            probes+=1
            if all(not m>>(-a-1)&1 or m>>(b-1)&1 for a,b in clauses):
                real.add((count(c,m),-sum(g[j.bit_length()-1] for j in bits(m))))
        expected={(h,v) for h,v in real if not any(u>=h and z<=v and (u,z)!=(h,v) for u,z in real)}
        rows=frontier(G,c,g,0,Work())
        assert {(h,v) for h,v,x in rows}==expected
        if sum(1 for a,b in normalize(G,c)[1] if a and b)<=5:
            check,_,_=scalar(G,c,g,0)
            assert set(check)<=set(support(rows))
    print('tiny',probes)
if __name__=='__main__':run()
