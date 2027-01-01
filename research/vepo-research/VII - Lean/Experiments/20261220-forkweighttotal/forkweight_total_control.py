"""Enumerate necessary constraints with six independent multiplicities."""
from itertools import product,permutations
from forkweight_tips_control import packet,observe
from forkslots_line_control import road
from forkexit_family_control import variants


def run(where,build=False):
    ids=[2,4,6]
    for i in [1,3,5,7]:
        c=5
        ext,w,lower=packet(where,ids,i,c)
        ok=[]
        for v in product(range(1,5),repeat=6):
            if all(3*v[j+3]+sum(v[:3])-v[j]+c-3+int(y>i)<=sum(v)
                   for j,y in enumerate(ids)):
                ok.append(v)
        best=min(map(sum,ok))
        arg=[v for v in ok if sum(v)==best]
        assert lower==best
        assert arg==[tuple([c-3+int(y>i) for y in ids]+[1]*3)]
        raw=[a for a,n in zip(dict.fromkeys(w),arg[0],strict=True) for _ in range(n)]
        free=[x for x in range(8) if x not in ids+[i]]
        cases=[g for _,g in variants(ids,8,i,5)]
        cases.extend(road(ids,free[:k],x,y,i) for x,y in permutations(ids,2) for k in range(c))
        for j,g in enumerate(cases):
            mx,a,b=observe(ext+g,raw)
            assert mx==w[-3:]
            assert (a[1]==b[1]==i)==(j==0)
        print(i,4096,len(ok),"minimum",best,arg,"checked on",len(cases),"worlds")
