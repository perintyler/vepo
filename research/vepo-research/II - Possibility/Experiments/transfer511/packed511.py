from collections import Counter,defaultdict
from fractions import Fraction
from joint_profile import recover, absent_mass
from spelling_files import family,assemble
from spelling_cost import bits,subsets,Work
from spelling_roots import polynomial
from spelling_cover import difference
import random

def load():
    paths,pairs,stable,v=recover()
    newer=defaultdict(dict)
    for s,z in v.items():
        if (c:=sum(z.values())):newer[len(s)][s]=c
    return pairs,stable,v,newer

def mandatory(m,t,v):
    old=new=0
    for a,b in m.logic.values():
        old|=a
        new|=b
    ans=0
    for s,row in v.items():
        if len(s)!=t.n:continue
        mean=absent_mass(row,0,0)
        ans+=mean
        if not t.fixed:ans-=absent_mass(row,old,new)
        key=t.index.get(s,0)
        if t.fixed&key:ans+=(t.n-1)*mean
        if t.optional&key:ans+=(t.n-1)*(mean-absent_mass(row,*m.logic[key]))
    return ans

def cubes(query,w):
    def go(items,mask,x):
        w.charge('nodes',1,400000)
        w.charge('terms',sum(map(len,items)))
        active=[]
        for row in items:
            c=row.get(0,0)
            if c+sum(y for a,y in row.items() if a and y>0)<=0:return
            if c+sum(y for a,y in row.items() if a and y<0)<=0:active.append(row)
        if not active:
            w.charge('leaves',1,400000)
            yield mask,x
            return
        rank=Counter()
        for row in active:
            for a,c in row.items():
                w.charge('votes',a.bit_count())
                for b in bits(a):rank[b]+=abs(c)
        b=max(rank,key=rank.get)
        assert not b&mask
        low=[{a:c for a,c in r.items() if not a&b} for r in active]
        yield from go(low,mask|b,x)
        for row,orig in zip(low,active):
            for a,c in orig.items():
                if a&b:row[a^b]=row.get(a^b,0)+c
        yield from go([{a:c for a,c in r.items() if c} for r in low],mask|b,x|b)
    yield from go(query,0,0)

def winners(m,menu,w):
    P={}
    for j in menu:
        terms=[(a,{x^a:y for x,y in z.items()}) for a,z in m.roots[j]]
        P[j]=polynomial(terms,w)
    total=0
    for j in menu:
        query=[]
        for i in menu:
            if i!=j:
                row=difference(P[i],P[j])
                row[0]=row.get(0,0)+int(i>j)
                query.append(row)
        for mask,off in cubes(query,w):
            total+=1<<(m.optional.bit_count()-mask.bit_count())
            yield j,mask,mask^off
    assert total==1<<m.optional.bit_count()

def fwht(a,row,w):
    w.charge('transform',len(row)*a.bit_count())
    for b in bits(a):
        for x in subsets(a^b):
            lo,hi=row[x],row[x|b]
            row[x],row[x|b]=lo+hi,lo-hi

def evalterms(t,m,v,j,w,depth):
    ans=Counter()
    classes=defaultdict(list)
    for s,z in v.items():
        if len(s)==t.n:classes[s[j]].append((s,z))
    for byte,a,_,states in m.details[j]:
        assert a.bit_count()<=depth
        values={}
        vars=set()
        for d in sorted(set(states.values())):
            z=Counter()
            w.charge('rows',1,2000000)
            if d:
                for s,row in classes[byte]:
                    if t.index.get(s,0)&d:continue
                    found,steps=t.lookup(d,j,s)
                    assert not found and steps>1
                    w.charge('queries',steps+len(row))
                    z[0]+=(steps-1)*(row[0]+sum(row.values()))
                    for i,c in row.items():
                        if i&m.optional:z[i]-=(steps-1)*c
            values[d]=z
            vars.update(z)
        for i in sorted(vars):
            row={x:values[d][i] for x,d in states.items()}
            fwht(a,row,w)
            for x,c in row.items():
                if c:ans[x^i]+=c<<(depth-a.bit_count())
    ans={a:c for a,c in ans.items() if c}
    w.charge('stored',len(ans),2000000)
    return ans

def planes(F,w):
    bad=Counter()
    planes=Counter()
    sign=0
    w['max_bits']=max(w['max_bits'],len(F))
    for i,(a,c) in enumerate(F.items()):
        w.charge('plane_build',a.bit_count()+abs(c).bit_count())
        mark=1<<i
        for b in bits(a):bad[b]|=mark
        if c<0:sign|=mark
        for b in bits(abs(c)):planes[b]|=mark
    planes=[(b,v) for b,v in planes.items()]
    active=sum(bad)
    def calc(mask,x):
        w.charge('unions',(active&~mask).bit_count()+x.bit_count())
        w.charge('sums',2*len(planes))
        missing=0
        for b in bits(active&~mask):missing|=bad[b]
        neg=sign
        for b in bits(x):neg^=bad[b]
        pos=~(neg|missing)
        neg&=~missing
        return sum(b*((v&pos).bit_count()-(v&neg).bit_count()) for b,v in planes)
    return calc

def mean(m,menu,F,w):
    calc={j:planes(z,w) for j,z in F.items()}
    mass=0
    samples={}
    for j,mask,x in winners(m,menu,w):
        samples.setdefault(j,(mask,x))
        val=calc[j](mask,x)
        assert val>=0
        mass+=val<<(m.optional.bit_count()-mask.bit_count())
    return Fraction(mass,1<<m.optional.bit_count()),samples

def main():
    pairs,stable,v,newer=load()
    w,u,a=Work(),Work(),Work()
    T,M,menus=family(pairs,stable,newer,w)
    assert sum(map(len,menus.values()))==400
    base=extra=0
    depth=12
    for n,t in T.items():
        m,menu=M[n],menus[n]
        F={j:evalterms(t,m,v,j,u,depth) for j in menu}
        try:cost,samples=mean(m,menu,F,a)
        except OverflowError:
            print('cut',n,dict(a),dict(u))
            raise
        for x in [0,m.optional]:
            d=t.encode({s for s in assemble(pairs,stable,x) if len(s)==n})
            scores=t.direct(d)
            j=min(menu,key=lambda i:scores[i])
            value=sum(-c if (b&x).bit_count()%2 else c for b,c in F[j].items())
            ref=0
            if d:
                for s,row in v.items():
                    if len(s)!=n or d&t.index.get(s,0):continue
                    twice=sum(c*(2 if not h or h&x else 0 if h&m.optional else 1) for h,c in row.items())
                    ref+=twice*(t.lookup(d,j,s)[1]-1)
            assert value==ref<<depth
        base+=mandatory(m,t,v)
        extra+=cost/(2<<depth)
        if m.optional.bit_count()>=10:print('length',n,len(menu),len(samples),a['nodes'],a['terms'],a['sums'])
    print('result',base,extra,base+extra,base+extra-Fraction(235192571,1024))
    print('work',dict(w),dict(u),dict(a))

if __name__=='__main__':main()
