from envelope import *
from git_line_order import lines,load
from trace_pair import compile_pair

def lcp(a,b):
    return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def trial(words,c):
    a,b=words
    p=compile_pair(a,b)
    f=may(words,c)
    guaranteed=sum(max(0,j-i+1) for i,j in p.intervals)
    joint=0
    for i,(lo,hi) in enumerate(p.intervals):
        for j in range(f[0][1][i],len(b)+1):
            if f[1][0][j]>i:
                break
            assert lo<=j<=hi
            joint+=1
    before=lcp(a,b)
    after=lcp(a[::-1],b[::-1])
    exact=before+after+2
    assert exact<=joint<=guaranteed
    if not embeds(a,b) and not embeds(b,a):
        assert exact==joint
        c['antichain']+=1
    c.update(cases=1,events=len(a)+len(b),guaranteed=guaranteed,joint=joint,exact=exact,
             may_loss=guaranteed>joint,exact_loss=joint>exact,
             overlap=before+after>min(len(a),len(b)),
             exact_kept=len(a)+len(b)-min(before+after,len(a),len(b)),
             possible=(len(a)+1)*(len(b)+1))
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
