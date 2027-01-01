from collections import Counter
from itertools import combinations,product
from math import comb
from random import Random
C=Counter()

def subsets(n):
    for k in range(1,n+1):
        yield from combinations(range(n),k)

def literal():
    for q,P in [(1,5),(2,9),(3,11)]:
        for d in [0,*range(2,q+1)]:
            marks=[q]+([q+d] if d else [])
            menus=[]
            for i in range(P):
                if i in marks:
                    menus.append(('10','11'))
                elif i-1 not in marks:
                    menus.append(('0','1'))
            pads=[('0','00')]*q
            outputs=set()
            for xs in product(*(pads+menus+pads)):
                C['vectors']+=1
                s=''.join(xs)
                if len(s)==P+3*q:
                    outputs.add(s)
            expected=0
            for S in subsets(q+1):
                e=sum(j-i==d for i,j in combinations(S,2))
                exponent=P-S[-1]+S[0]-len(marks)*len(S)+e
                expected+=(-1)**(len(S)+1)*(1<<exponent)
            assert len(outputs)==expected
            C['literal']+=1
            print('literal',q,P,marks,expected)

def packed():
    for q in range(2,8):
        K=2*q+3
        D=K*(q+2)**2
        for bits in range(1<<(q-1)):
            allowed={d for d in range(2,q+1) if bits>>(d-2)&1}
            marks=[]
            pos=q+1
            for d in sorted(allowed):
                for _ in range(K):
                    marks.extend((pos,pos+d))
                    pos+=d+q+2
            while len(marks)<D:
                marks.append(pos)
                pos+=q+2
            P=pos
            assert len(marks)==D and P>=(q+1)*D+q
            M=sum(1<<p for p in marks)
            total=0
            table=Counter()
            for S in subsets(q+1):
                k=len(S)
                span=S[-1]-S[0]
                mask=0
                for i in S:
                    mask|=M<<i
                e=sum(j-i in allowed for i,j in combinations(S,2))
                assert mask.bit_count()==k*D-K*e
                total+=(-1)**(k+1)*(1<<(P-span-mask.bit_count()))
                table[k,e]+=1<<(q-span)
                C['subsets']+=1
            assert total%(1<<(P-(q+1)*D-q))==0
            z=total>>(P-(q+1)*D-q)
            for k in range(q+1,0,-1):
                for e in range((q+2)**2):
                    a=((-1)**(k+1)*z)%(1<<K)
                    assert a==table[k,e]
                    z=(z-(-1)**(k+1)*a)>>K
            assert not z
            C['packed']+=1
            C['maxP']=max(P,C['maxP'])

def endpoint(n,E):
    h=n+2
    marks=[0]
    seen=set()
    while len(marks)<n:
        v=marks[-1]+1
        while any(v-x in seen for x in marks):
            v+=1
        seen.update(v-x for x in marks)
        marks.append(v)
    T=4*(marks[-1]+1)
    q=10*h*T
    t=[h*(4*T+r) for r in marks]
    allowed={q,*t,*(q-x for x in t)}
    allowed.update(t[j]-t[i] for i,j in E)
    assert min(allowed)>=2 and all(x%h==0 for x in allowed)
    def count(S,options):
        C['nodes']+=1
        assert C['nodes']<=4_000_000
        span=S[-1]
        digits[len(S)]+=(q+1-span)<<(q-span)
        for j,x in enumerate(options):
            count(S+[x],[y for y in options[j+1:] if y-x in allowed])
    digits=Counter()
    count([0],sorted(allowed))
    assert digits[2]%(1<<h)==1
    truth=Counter(len(S) for S in subsets(n) if all(pair in E for pair in combinations(S,2)))
    for k in range(1,n+1):
        assert digits[k+2]%(1<<h)==2*truth[k]
    assert not any(v%(1<<h) for k,v in digits.items() if k>n+2)
    C['graphs']+=1
    C['maxq']=max(q,C['maxq'])

if __name__=='__main__':
    literal()
    packed()
    rng=Random(321)
    for n in range(1,9):
        edges=list(combinations(range(n),2))
        for bits in (range(1<<len(edges)) if n<=4 else [0,-1,*[rng.getrandbits(len(edges)) for i in range(4)]]):
            endpoint(n,{e for i,e in enumerate(edges) if bits>>i&1})
    print(C)
