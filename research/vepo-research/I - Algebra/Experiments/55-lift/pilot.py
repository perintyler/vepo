from git_line_order import lines,load
from lift import stages,embeds
from collections import Counter

ids,_,regular,_,source=load()
print(ids[-1],source)
C=Counter()
for path,versions in sorted(regular.items()):
    for (_,s),(_,t) in zip(versions,versions[1:]):
        if not s or not t or s==t or max(len(s),len(t))>10000:
            continue
        if C['cases']>=100 or C['bytes']+len(s)+len(t)>2000000:
            continue
        C['bytes']+=len(s)+len(t)
        a,b=tuple(lines(s)),tuple(lines(t))
        if max(len(a),len(b))>160 or C['cells']+len(a)*len(b)>400000:
            continue
        C['cells']+=len(a)*len(b)
        plan,ranks=stages([a,b],C,950000)
        assert sum(len(x) for group in plan for x in group)<=len(a)+len(b)
        C.update(cases=1,initial=len(a)+len(b),stages=len(plan),rank=ranks[0],
                 kept=sum(len(x) for group in plan for x in group),choice=sum(len(g)>1 for g in plan),
                 deterministic=all(len(g)==1 for g in plan),split=len(plan)>1,
                 initial_bytes=len(s)+len(t),kept_bytes=sum(len(t) for g in plan for x in g for t in x))
        # Every common subsequence of the inputs must embed in every staged trace.
        # Check two selected paths and receipt of each corresponding input.
        for j,src in enumerate((a,b)):
            idx=0
            for group in plan:
                options=[]
                for piece in group:
                    i=idx
                    for line in piece:
                        while i<len(src) and src[i]!=line:
                            i+=1
                        i+=1
                    options.append(i)
                idx=min(options)
            assert idx<=len(src)
        C['peak']=max(C['peak'],max(map(len,plan),default=0))
        assert C['initial']<=500000
print(C)
