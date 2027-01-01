from front503 import *
from functools import reduce
from operator import or_
def recover_fronts():
    pairs,stable,v=recover()
    cases=[fiber(pairs,stable,x) for x in (0,(1<<len(pairs))-1)]
    w,u,a=Work(),Work(),Work()
    out=[{},{}]
    for t,m in models(pairs,stable,v,w):
        g=graph(t,m,w)
        for k,(keys,x,free) in enumerate(cases):
            keys={s for s in keys if len(s)==t.n}
            d=t.encode(keys)
            F=front(t,g,d,v,x,free,u)
            if len(F)<2:continue
            f,h=F
            cols=list(bits(free))
            c=h[0]-f[0]
            row={cols[i-1]:h[i]-f[i] for i in diffset(F)}
            out[k][t.n]=(c,row)
            for y in [0,free,free&0x5555555555555555555555555555555555555555]:
                for obs in [0,free,free&0x3333333333333333333333333333333333333333]:
                    p=profile(t,v,x|(obs&y))
                    q=profile(t,v,x|(obs&y)|(free^obs))
                    target=min(2*a0+sum(coeff*((2*bool(y&b)) if b&obs else 1) for b,coeff in zip(cols,rest)) for a0,*rest in F)
                    assert direct(keys,t.n,Counter(p)+Counter(q),a)==target
    print('build',dict(w),dict(u),dict(a))
    return out

def cover(rows,w):
    simple=[]
    for r in sorted(set(rows),key=lambda z:(z.bit_count(),z)):
        assert r
        w.charge('subsume',len(simple))
        if not any(s&r==s for s in simple):simple.append(r)
    @cache
    def go(mask):
        w.charge('search',1,400000)
        if not mask:return 0
        w.charge('cover',len(mask)*mask[0].bit_count())
        sols=[]
        for b in bits(mask[0]):
            child=go(tuple(r for r in mask if not r&b))
            sols.append(child|b)
        return min(sols,key=lambda s:(s.bit_count(),s))
    result=go(tuple(simple))
    go.cache_clear()
    assert all(r&result for r in rows)
    return result,len(simple)

def observe(out,w):
    active=reduce(or_,(sum(row) for c,row in out.values()),0)
    dim=active.bit_count()
    scale=2<<dim
    factors=[]
    assert len(out)<=10
    actions=1<<len(out)
    ones=[sum(1<<j for j in range(actions) if j>>i&1) for i in range(len(out))]
    for i,(c,row) in enumerate(out.values()):
        m=sum(row)
        table={}
        w.charge('ternary',3**m.bit_count(),2000000)
        for s in subsets(m):
            bias=2*c+sum(row[b] for b in bits(m^s))
            total=sum(min(0,bias+2*sum(row[b] for b in bits(z))) for z in subsets(s))
            table[s]=total<<(dim-s.bit_count())
        perfect=table[m]
        sign={s:c+sum(row[b] for b in bits(s)) for s in table}
        factors.append((m,{s:v-perfect for s,v in table.items()},sign,ones[i]))
    loss={}
    patterns=Counter()
    w.charge('cube',1<<dim,2000000)
    w.charge('factors',len(factors)<<dim)
    for s in subsets(active):
        loss[s]=sum(g[s&m] for m,g,sign,a in factors)
        possible=(1<<actions)-1
        for m,g,sign,a in factors:
            value=sign[s&m]
            if value:possible&=a if value<0 else ~a
        patterns[possible]+=1
    full,essential=cover(patterns,w)
    opt=[None]*(dim+1)
    for s,v in loss.items():
        k=s.bit_count()
        if opt[k] is None or (v,s)<opt[k]:opt[k]=(v,s)
    greedy=0
    frontier=[]
    for k,(v,s) in enumerate(opt):
        frontier.append((Fraction(v,scale),s,Fraction(loss[greedy],scale)))
        if greedy!=active:greedy=min((greedy|b for b in bits(active^greedy)),key=lambda a:(loss[a],a))
    return frontier,full,patterns,essential

def main():
    for out,expected in zip(recover_fronts(),(Fraction(533,1024),2)):
        w=Work()
        print('forms',[(n,c,[(b.bit_length()-1,d) for b,d in row.items()]) for n,(c,row) in out.items()])
        frontier,labels,p,e=observe(out,w)
        assert frontier[0][0]==expected
        for k,(v,s,g) in enumerate(frontier):
            print('budget',k,v,g,[b.bit_length()-1 for b in bits(s)])
            if v==g==0:break
        print('patterns',len(p),e,'labels',labels.bit_count(),[b.bit_length()-1 for b in bits(labels)],dict(w))
if __name__=='__main__':main()
