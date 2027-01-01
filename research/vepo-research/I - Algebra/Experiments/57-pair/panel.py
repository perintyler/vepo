from collections import Counter
from git_line_order import lines,load
import trace_pair,trace_plan

c=Counter()
def search(side,right):
    def bisect(seq,v):
        c[side+'_calls']+=1
        lo,hi=0,len(seq)
        while lo<hi:
            mid=(lo+hi)//2
            c[side+'_comparisons']+=1
            if (v<seq[mid] if right else not seq[mid]<v):
                hi=mid
            else:
                lo=mid+1
        return lo
    return bisect
trace_pair.bisect_left=search('pair',False)
trace_pair.bisect_right=search('pair',True)
trace_plan.bisect_left=search('dfa',False)
def trial(words,reference):
    plan=trace_pair.compile_pair(*words,work=c)
    if reference:
        assert plan.stages==trace_plan.compile_traces(words,work=c).stages
    c.update(cases=1,events=sum(map(len,words)),stages=len(plan.stages),
             legal=sum(max(0,j-i+1) for i,j in plan.intervals))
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
        trial((a,b),True)
print('git',c)
for n in (256,8192):
    for mode,pair in [('distinct',(tuple(range(n)),tuple(range(n-1))+(-1,))),
                      ('unary',('a'*n,'a'*(n-1))),('alternating',('ab'*(n//2),'ba'*(n//2))),
                      ('disjoint',('a'*n,'b'*n))]:
        c=Counter()
        trial(pair,n<=256)
        print(n,mode,c)
