from collections import Counter
from git_replay import Index,fold,snapshot,TIP,git
from verify_prices import history
from checkpoints import tree,line
from guards import Leaf
jobs,edges,p=history()
ids=git('rev-list','--reverse','--first-parent',TIP).decode().splitlines()
frames=[[p for p,_,_ in j] for j in jobs]
n=len(jobs)
class Confined(Index):
    def change(self,p,v):
        assert p in self.allowed
        super().change(p,v)
def run(selected):
    z=Confined()
    rows=calls=0
    sizes=[]
    for i,job in enumerate(jobs):
        z.allowed=set(frames[i])
        assert z.execute(fold(job,Counter()))
        sizes.append(len(z.files))
        if i in selected:
            oracle=snapshot(ids[i])
            assert z.files==oracle
            calls+=1
            rows+=len(oracle)
    return calls,rows,sizes
def summarize(tag,s):
    print(tag,len(s),sum(sizes[i] for i in s),sorted(s)[:12])
calls,rows,sizes=run(set(range(n)))
print(TIP,calls,rows,flush=True)
packed=tree(range(-1,n-1),frames)
u=line(frames,[1]*n)
weighted=line(frames,[1+i for i in sizes])
lex=line(frames,[1+rows+i for i in sizes])
print('kernel',len(u.kernels),sum(a==b for a,b in u.kernels))
assert len(packed.selected)==u.cost==len(lex.selected)
for tag,s in [('packed',packed.selected),('unit',u.selected),('lex',lex.selected),('weighted',weighted.selected)]:
    summarize(tag,s)
for s in {lex.selected,weighted.selected}:
    a,b,c=run(set(s))
    assert a==len(s) and b==sum(sizes[i] for i in s) and c==sizes
    print('selective',a,b,flush=True)
# Omit each packed point, change a key in its private component.
covered=set(packed.selected)
stats=Counter()
for i,key in packed.witnesses:
    end=next((t for t in range(i+1,n) if key in frames[t]),n)
    assert covered.intersection(range(i,end))=={i}
    v=next(after for p,old,after in jobs[i] if p==key)
    fault=Leaf(0o100755 if v is None or v.mode!=0o100755 else 0o100644,b'wrong')
    assert fault!=v
    assert all(key not in frames[t] for t in range(i+1,end))
    stats['faults']+=1
    stats['transient']+=end<n
    stats['span']+=end-i
print(stats)
for width in (2,8,32,n):
    flat=[set().union(*map(set,frames[i:i+width])) for i in range(0,n,width)]
    net=[{p for p,v in fold([e for j in jobs[i:i+width] for e in j],Counter()).updates()}
         for i in range(0,n,width)]
    print('blocks',width,len(net),line(flat,[1]*len(net)).cost,line(net,[1]*len(net)).cost)
def replay(s,p,v):
    if v is None:s.pop(p,None)
    else:s[p]=v
correct={}
worlds=[{} for _ in packed.witnesses]
mismatch=Counter()
for t,job in enumerate(jobs):
    for p,old,v in job:
        assert correct.get(p)==old
        replay(correct,p,v)
    for (i,key),wrong in zip(packed.witnesses,worlds):
        for p,old,v in job:
            replay(wrong,p,Leaf(0o100644,b'injected') if (i,key)==(t,p) else v)
        if t in covered:
            assert (correct!=wrong)==(t==i)
        if correct!=wrong:mismatch[i]+=1
assert sum(mismatch.values())==stats['span']
print('injections',len(mismatch),sum(mismatch.values()))
