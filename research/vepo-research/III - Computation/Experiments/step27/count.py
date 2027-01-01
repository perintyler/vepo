"""Explicit four-menu #Distinct experiment. Python 3.13.12."""
from itertools import combinations,combinations_with_replacement,product
from collections import Counter
from math import comb
from hashlib import sha256
import json
PAD=('0','00');W=('0','1');Z=('00','10');O=('10','11')

def ruler(n):
    # Short fixture labels. The proof gives explicit digit labels too.
    labels=[0];v=0
    while len(labels)<n:
        v+=1
        sums=[sum(t) for t in combinations_with_replacement(labels+[v],3)]
        if len(sums)==len(set(sums)):labels.append(v)
    return labels

def build(labels,edges,g=None):
    n=len(labels)
    if g is None:
        g=1
        while 1<<g<=2*(g*labels[-1]+1)*(1+2*(1<<n)):g+=1
    q=labels[-1]*g
    ok={g*(labels[j]-labels[i]) for i,j in edges}
    middle=[W]*(q+1)
    for d in range(1,q+1):
        if d not in ok:
            middle.extend([Z]+[W]*(d-1)+[O]+[W]*(q+2))
    for _ in range(2*len(ok)):middle.extend([Z]+[W]*(q+2))
    menus=[PAD]*q+middle+[PAD]*q
    length=3*q+sum(len(a) for a,_ in middle)
    return menus,length,g,q

def count(menus,length,w):
    # No ruler, graph, g or mark count. Recover padding reachability
    # from actual alternatives. Middle has independent wildcard slots.
    t=0
    while menus[t]==PAD:t+=1
    assert menus[-t:]==[PAD]*t
    def reach(rows):
        lengths={0}
        for pair in rows:
            w['padding_states']+=len(lengths)
            lengths={a+len(b) for a in lengths for b in pair}
        return lengths
    left=reach(menus[:t]);right=reach(menus[-t:])
    fixed=[[],[]]
    for a,b in menus[t:-t]:
        assert len(a)==len(b) and sum(x!=y for x,y in zip(a,b))==1
        for x,y in zip(a,b):
            for s in range(2):fixed[s].append(str(int(x==y==str(s))))
    p=len(fixed[0]);w['middle_positions']+=p
    z,o=[int(''.join(row[::-1]),2) for row in fixed]
    shifts=[]
    for u in sorted(left):
        v=length-p-u
        if v not in right:continue
        zero=(z<<u)|((1<<u)-1)|(((1<<v)-1)<<(length-v))
        shifts.append((zero,o<<u))
    w['shift_masks']+=len(shifts)
    total=0
    def visit(begin,zeros,ones,sgn):
        nonlocal total
        for j in range(begin,len(shifts)):
            w['trial']+=1
            az,ao=shifts[j]
            if (az&ones) or (ao&zeros):continue
            nz,no=az|zeros,ao|ones
            w['retained']+=1
            total+=sgn*(1<<(length-(nz|no).bit_count()))
            visit(j+1,nz,no,-sgn)
    visit(0,0,0,1)
    return total

def extract(total,n,g,q,p):
    ans=Counter({0:1,1:n});counts=Counter()
    for k in range(1,n+1):
        for span in range(0,q+1,g):
            exp=p-span-k*2*q
            assert exp>=1
            t=(total+(1<<(exp-1)))>>exp
            total-=t<<exp
            if k%2==0:t=-t
            assert t>=0
            if k==1:
                assert t==(q+1 if span==0 else 0)
                continue
            if t:
                div=(q+1-span)*(1 if k==2 else 2)
                assert not t%div
                counts[k,span]=t//div;ans[k]+=t//div
    assert total==0
    return ans,counts

def brute(menus,length):
    out=set()
    for v in product(*menus):
        x=''.join(v)
        if len(x)==length:out.add(x)
    return len(out)
def run():
    # Tiny arbitrary middle masks, including ones outside the reduction.
    w=Counter()
    for t in [1,2]:
        for m in range(1,5):
            for middle in product([W,Z,O],repeat=m):
                menus=[PAD]*t+list(middle)+[PAD]*t
                length=3*t+sum(len(a) for a,_ in middle)
                assert count(menus,length,w)==brute(menus,length)
                w['vectors']+=1<<len(menus);w['cases']+=1
    print('tiny',dict(w))
    for n in range(2,5):
        x=ruler(n)
        pairs=list(combinations(range(n),2))
        total=Counter()
        for mask in range(1<<len(pairs)):
            edges={p for j,p in enumerate(pairs) if mask>>j&1}
            menus,length,g,q=build(x,edges)
            assert set(menus)<={W,Z,O,PAD}
            assert all(len(a) in (1,2) and len(b) in (1,2) and a!=b for a,b in menus)
            work=Counter()
            z=count(menus,length,work)
            k_counts,spans=extract(z,n,g,q,length-3*q)
            expect=Counter();predict=Counter()
            for k in range(n+1):
                for a in combinations(range(n),k):
                    if all(e in edges for e in combinations(a,2)):
                        expect[k]+=1
                        if k>=2:predict[k,g*(x[a[-1]]-x[a[0]])]+=1
            assert k_counts==expect and spans==predict
            work['symbols']=sum(len(a)+len(b) for a,b in menus)
            work['menus']=len(menus);work['instances']=1
            work['under_cap']=int(length+15<=65536)
            total.update(work)
            print(n,mask,g,q,length,len(menus),z.bit_length(),sha256(z.to_bytes((z.bit_length()+7)//8,'big')).hexdigest(),sum(k_counts.values()))
        print('graphs',n,x,json.dumps(total))
if __name__=='__main__':run()

