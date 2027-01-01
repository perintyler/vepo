from collections import Counter
from trace_cuts import compile_sparse
from trace_plan import compile_traces
from git_line_order import lines,load

def trial(words,c):
    a=compile_sparse(words,work=c)
    b=compile_traces(words,work=c)
    assert a==b
    c.update(cases=1,events=sum(map(len,words)),stages=len(a.stages))
    assert c['matches']<=200000 and c['triggers']<=500000
ids,_,regular,_,source=load()
print(ids[-1],source)
c=Counter()
for path,versions in sorted(regular.items()):
    for (_,s),(_,t) in zip(versions,versions[1:]):
        if not s or not t or s==t or max(len(s),len(t))>10000:
            continue
        if c['cases']>=100 or c['bytes']+len(s)+len(t)>2000000:
            continue
        c['bytes']+=len(s)+len(t)
        a,b=tuple(lines(s)),tuple(lines(t))
        if max(len(a),len(b))>160 or c['cells']+len(a)*len(b)>400000:
            continue
        c['cells']+=len(a)*len(b)
        trial((a,b),c)
print('git',c)
for n in (16,64,256):
    for mode,pair in [('distinct',(tuple(range(n)),tuple(range(n-1))+(-1,))),
                      ('unary',('a'*n,'a'*(n-1))),('alternating',('ab'*(n//2),'ba'*(n//2)))]:
        c=Counter()
        trial(pair,c)
        print(n,mode,c)
