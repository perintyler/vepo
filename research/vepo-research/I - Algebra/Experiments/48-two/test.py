from itertools import product,combinations
from collections import Counter
from math import comb
from random import Random
C=Counter()

def book(kind):
    C[kind]+=1
    assert sum(C[x] for x in ['literal','patterns','subsets','calls','pairs'])<=5000000

def literal(P,M,q):
    counts={}
    groups={}
    K=['A' if p in M else 'B' for p in range(P)]
    choices={'A':['0','00'],'B':['00','01']}
    for l,r in product([0,1],repeat=2):
        word=['A']*(2*q-l)+K+['A']*(2*q-r)
        out=set()
        for bits in product(*(choices[x] for x in word)):
            book('literal')
            if 2*len(word)-sum(map(len,bits))!=2*q:
                continue
            text='00'*l+''.join(bits)+'00'*r
            out.add(text)
            if not l and not r:
                i=sum(len(x)==1 for x in bits[:2*q])
                j=sum(len(x)==1 for x in bits[-2*q:])
                groups.setdefault(text,set()).add((i,j))
        counts[l,r]=len(out)
        assert out=={s for s,G in groups.items() if any(i<=2*q-l and j<=2*q-r for i,j in G)}
    delta=counts[0,1]+counts[1,0]-counts[0,0]-counts[1,1]
    assert delta==sum(G=={(0,2*q),(2*q,0)} for G in groups.values())
    if K==K[::-1]:
        assert counts[0,1]==counts[1,0]
    print('literal',P,sorted(M),q,counts,delta)
    return delta

def union(cubes):
    def rec(c):
        book('calls')
        keep=[]
        for x in sorted(c,key=int.bit_count,reverse=True):
            if not any(x&y==x for y in keep):
                keep.append(x)
        if len(keep)<2:
            return (1<<keep[0].bit_count()) if keep else 0
        common=keep[0]
        for x in keep:
            common&=x
        bit=(keep[0]^keep[1])&-(keep[0]^keep[1])
        return (rec({x&~(bit|common) for x in keep})+
                rec({x&~(bit|common) for x in keep if x&bit}))<<common.bit_count()
    return rec(set(cubes))

def check(P,M,q,g,DIST):
    family={}
    for mask in range(1<<len(M)):
        z=mask.bit_count()
        for i in range(2*q-z+1):
            book('patterns')
            j=2*q-z-i
            pos=4*q-i
            free=0
            k=0
            for t in range(P):
                if t in M:
                    pos+=2-((mask>>k)&1)
                    k+=1
                else:
                    free|=1<<(pos+1)
                    pos+=2
            assert pos+4*q-j==2*P+6*q
            family[i,j,mask]=free
    endpoints={(0,2*q,0),(2*q,0,0)}
    both=family[0,2*q,0]&family[2*q,0,0]
    reject=[x&both for key,x in family.items() if key not in endpoints]
    exact=(1<<both.bit_count())-union(reject)
    if not g:
        assert exact==literal(P,M,q)
        return
    bad=[x for (i,j,m),x in family.items() if m or i%2]
    for x in bad:
        assert (x&both).bit_count()<=P-q-g
    clean=0
    for k in range(2,q+2):
        for sub in combinations(range(1,q),k-2):
            book('subsets')
            S=(0,*sub,q)
            e=sum(y-x in DIST for x,y in combinations(S,2))
            cells={i+p for i in S for p in M}
            assert len(cells)==k*len(M)-e
            clean+=(-1)**k*(1<<(P-q-len(cells)))
    assert clean==(1<<both.bit_count())-union([x&both for (i,j,m),x in family.items()
                      if not m and i%2==0 and 0<i<2*q])
    assert 0<=clean-exact<=len(bad)*(1<<(P-q-g))
    C['phase']+=1
    C['nonzero_loss']+=int(clean>exact)

def arithmetic(q,n,E):
    T=n+2
    K=2*((T+2)*(q+1).bit_length()+4)
    D=K*(T+2)**2
    base=(max(q,T)+2)*D
    assert base<2_000_000
    total=0
    table=Counter()
    for k in range(2,q+2):
        for sub in combinations(range(1,q),k-2):
            book('subsets')
            S=(0,*sub,q)
            e=sum(y-x in E for x,y in combinations(S,2))
            table[k,e]+=1
            shift=base-k*D+K*e
            total+=(-1)**k*(1<<shift)
    for k in range(2,min(q+1,T)+1):
        scale=1<<(base-k*D)
        for error in (0,1<<(base-T*D-4)):
            z=((-1)**k*((total-error+scale//2)//scale))%(1<<D)
            assert z>>(K*comb(k,2))==table[k,comb(k,2)]
            for e in range(comb(k,2)+1):
                assert z%(1<<K)==table[k,e]
                z>>=K
        C['layers']+=1

for q in [1,2]:
    for M in [set(),{4},{2,6},{1,2,7},{1,3,5,7}]:
        check(9,M,q,0,set())
for g in [1,2,4,7]:
    for q in range(g+1,11):
        for d in range(g+1,q+1):
            margin=2*q+g+3
            check(2*margin+d+1,{margin,margin+d},q,g,{d})
rng=Random(890)
for q in range(3,15):
    for n in [1,3,5]:
        for E in [set(range(1,q+1)),{q},{x for x in range(1,q+1) if rng.randrange(2)}]:
            arithmetic(q,n,E)
print(C)
