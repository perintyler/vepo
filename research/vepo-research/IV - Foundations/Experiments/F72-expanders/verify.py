from collections import defaultdict, Counter
from fractions import Fraction
from itertools import combinations

charged=0
def charge(n):
    global charged
    assert charged+n<=130000
    charged+=n

def tree(parts,sgn,rows):
    if len(parts)==1:return parts[0]
    a=len(parts)//2
    x,y=sorted((tree(parts[:a],sgn,rows),tree(parts[a:],sgn,rows)))
    assert not x&y and (x,y) not in rows
    rows[x,y]=sgn
    return x|y

def check(rows,n,masks):
    known={(1<<n)-1}|{1<<j for j in range(n)}
    cuts=defaultdict(list)
    for i,((x,y),sign) in enumerate(rows.items()):
        for w,s in ((x,-sign),(y,-sign),(x|y,sign)):
            cuts[w].append((i,s))
    assert len(cuts)==masks and known<=cuts.keys()
    found={(x,y) for x,y in combinations(sorted(cuts),2) if not x&y and x|y in cuts}
    assert found==rows.keys(),(found-rows.keys(),rows.keys()-found)
    for w,uses in cuts.items():
        assert sorted(s for i,s in uses)==([1 if w.bit_count()>1 else -1] if w in known else [-1,1])
    return {w:tuple(i for i,s in uses) for w,uses in cuts.items() if w not in known}

for k in range(3,8):
    n=12*k
    for m in (30*k-1,2*n-1):
        charge(m*(m-1)//2+5*m)
    charge((1<<(2*k))+3*k)
    edges=[(a,k+(a+j)%k) for a in range(k) for j in range(3)]
    h=min(Fraction(sum(((S>>u)^(S>>v))&1 for u,v in edges),S.bit_count())
          for S in range(1,1<<(2*k)) if S.bit_count()<=k)
    assert h>0
    rows={}
    group={}
    site={(e,j):1<<(4*i+j) for i,e in enumerate(edges) for j in range(4)}
    cells={e:sum(site[e,j] for j in range(4)) for e in edges}
    stars=[]
    for v in range(2*k):
        inc=[e for e in edges if v in e]
        before=len(rows)
        star=tree([cells[e] for e in inc],1 if v<k else -1,rows)
        group[v]=[before,before+1]
        if v<k:
            stars.append(star)
        else:
            layers=[tree([site[e,j] for e in inc],1,rows) for j in range(4)]
            assert tree(layers,1,rows)==star
    tree(stars,1,rows)
    assert len(rows)==16*k-1
    links=check(rows,n,30*k-1)
    assert len(links)==18*k-2
    use=Counter()
    internal={tuple(sorted(vs)):w for w,vs in links.items()}
    for e,w in cells.items():
        use[w]+=1
        for v in e:
            idx,=set(links[w])&set(group[v])
            if idx!=group[v][1]:use[internal[tuple(group[v])]]+=1
    assert max(use.values())<=3
    control={}
    tree([1<<j for j in range(n)],1,control)
    assert len(check(control,n,2*n-1))==n-2
    print(k,n,len(rows),len(links),h,max(use.values()),len(control),charged)
