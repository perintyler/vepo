"""Bounded combinatorial audit. Tuple keys, expanded witnesses, schoolbook additions."""
from collections import Counter, defaultdict
from bisect import bisect_right
from itertools import product
from math import prod
from random import Random
import sys

def audit(M, cuts, tiny=True):
    c=Counter()
    widths=[len(m[0]) if m else 0 for m in M]
    c['occ']=prod(map(len,M))
    c['distinct']=prod(len(set(m)) for m in M)
    c['N']=len(cuts)+sum(len(s)+1 for m in M for s in m)
    if not c['occ']:
        return c
    assert all(all(len(s)==w for s in m) for m,w in zip(M,widths))
    n=sum(widths)
    bounds=sorted(set([0,n]+cuts))
    spans=list(zip(bounds,bounds[1:]))
    def observe(z):
        s=''.join(m[i] for m,i in zip(M,z))
        out=[]
        for a,b in spans:
            c['oracle_bytes']+=b-a
            out.append((s.count('\n',a,b),s.rfind('\n',a,b)))
        return tuple(out)
    def zone(i):
        return bisect_right(bounds,i)-1
    forced=[False]*(n+1)
    parts=[]
    offset=0
    for j,(m,w) in enumerate(zip(M,widths)):
        if not w:
            continue
        parts.append((j,offset,offset+w))
        offset+=w
    for j,l,h in reversed(parts):
        if l in bounds: continue
        end=min(h,bounds[zone(l)+1])
        forced[l]=(end==h and forced[h]) or all('\n' in s[:end-l] for s in M[j])
    def leaf(j,l,h,prune=True):
        out={}
        for i,s in enumerate(M[j]):
            key=[]
            for t in range(zone(l),zone(h-1)+1):
                a,b=max(l,bounds[t]),min(h,bounds[t+1])
                r=0
                last=-1
                for k in range(a,b):
                    if s[k-l]=='\n':
                        r+=1
                        last=k
                key.append((r,-1 if prune and b==h and forced[h] else last))
            out.setdefault(tuple(key),((j,i),))
        return out
    def basic(a,b,at):
        if at in bounds: return a+b
        x,i=a[-1]
        y,j=b[0]
        return a[:-1]+((x+y,j if y else i),)+b[1:]
    def join(A,B,at):
        c['naive_pairs']+=len(A)*len(B)
        out={}
        if at in bounds:
            for a,b in product(A,B):
                c['cross']+=1
                out[a+b]=A[a]+B[b]
        else:
            left=defaultdict(dict)
            right=defaultdict(dict)
            for a in A:
                left[a[:-1]][a[-1][0]]=a
            for b in B:
                y,last=b[0]
                if y:
                    right[b[1:],last][y]=b
                else:
                    for a in A:
                        c['zero']+=1
                        key=a+b[1:]
                        assert key not in out
                        out[key]=A[a]+B[b]
            zeros=len(out)
            pos=0
            for (prefix,L),((suffix,last),R) in product(left.items(),right.items()):
                c['groups']+=1
                c['support_input']+=len(L)+len(R)
                sums={}
                for x,y in product(L,R):
                    c['schoolbook']+=1
                    sums[x+y]=(L[x],R[y])
                assert len(sums)>=max(len(L),len(R))
                c['support_output']+=len(sums)
                pos+=len(sums)
                for r,(a,b) in sums.items():
                    key=prefix+((r,last),)+suffix
                    assert basic(a,b,at)==key
                    out[key]=A[a]+B[b]
            assert max(zeros,pos)<=len(out)
            c['collisions']+=zeros+pos-len(out)
        assert len(out)>=len(A)+len(B)-1
        if tiny:
            assert set(out)=={basic(a,b,at) for a,b in product(A,B)}
        return out
    layers=Counter()
    def balanced(a,b,level):
        if a+1==b:
            out=leaf(*parts[a])
        else:
            k=(a+b)//2
            out=join(balanced(a,k,level+1),balanced(k,b,level+1),parts[k][1])
        c['nodes']+=1
        c['entries']+=len(out)
        layers[level]+=len(out)-1
        return out
    F=balanced(0,len(parts),0) if parts else {():()}
    c['K']=len(F)
    assert all(v<len(F) for v in layers.values())
    for key,back in F.items():
        z=[0]*len(M)
        for j,i in back:
            z[j]=i
        assert len(back)==len(parts) and observe(z)==key
    for prune in [False,True]:
        label='pruned' if prune else 'prefix'
        cur={()}
        for j,l,h in parts:
            words=leaf(j,l,h,prune)
            c[label]+=len(cur)*len(words)
            cur={basic(a,b,l) for a,b in product(cur,words)}
            if prune: assert len(cur)<=len(F)
        assert cur==set(F)
    if tiny:
        assert c['occ']<=256
        seen=Counter(observe(z) for z in product(*(range(len(m)) for m in M)))
        assert set(seen)==set(F)
        c['direct']+=sum(seen.values())
        base=[0]*len(M)
        sig=observe(base)
        free=1
        for j,m in enumerate(M):
            admitted=0
            for i in range(len(m)):
                base[j]=i
                admitted+=observe(base)==sig
            free*=admitted
            base[j]=0
        assert free<=seen[sig]
        c['base_product']=free
        c['base_class']=seen[sig]
        c['strict_gap']=int(free<seen[sig])
    return c

print(sys.version)
rng=Random(351219)
totals=Counter()
for _ in range(620):
    M=[]
    n=0
    for j in range(rng.randrange(0,6)):
        w=rng.randrange(6)
        n+=w
        M.append([''.join(rng.choice('\nx ') for _ in range(w)) for i in range(rng.randint(1,3))])
    cuts=[rng.randrange(n+1) for _ in range(rng.randrange(7))]
    totals+=audit(M,cuts)
print('random620',dict(totals))
bit=[' ','\n']
cross=['\nx','x\n']
for name,M,cuts,expect in [
        ('empty', [[]],[],0),
        ('zero', [['','']],[],1),
        ('tied',[cross],[1],2),
        ('compensate',[bit,bit,['\n']],[],3),
        ('variable-reset',[bit,cross],[],4),
        ('new-cut',[['\nxx\n','x\nx\n']],[],1),
        ('refine',[['\nxx\n','x\nx\n']],[1],2),
        ('duplicates',[['\n','\n',' '],['x','x']],[],2)]:
    c=audit(M,cuts)
    print(name,dict(c))
    assert c['K']==expect
k=18
big=0
for name,M,cuts,expect in [
        ('erased',[[' '*i+'\n'+' '*(k-i-1) for i in range(k)]]+[['a','b']]*(k*k)+[['\n']],[],1),
        ('weight',[bit]*128+[['\n']],[],129),
        ('free-last',[bit]*34,[],596),
        ('3zones',([bit]*6+[['\n']])*3,[7,14],343),
        ('bridges',[cross]*8,list(range(1,16,2)),256),
        ('LF-holes', [['   ','\n\n\n']]*32+[['\n']],[],33),
        ('no-savings',[bit]*10,list(range(1,10)),1024)]:
    c=audit(M,cuts,False)
    big+=sum(c[s] for s in ['naive_pairs','cross','zero','schoolbook','prefix','pruned'])
    print(name,dict(c))
    assert c['K']==expect and big<=300000
print('large transition charge',big)

