from dynamic758 import *
from live725 import Limit

def plan(a,mode):
    seq=order(a)[0]
    if mode=='base':return seq,{}
    w=Limit()
    plain,wide,_,_,u=order(a,False)
    rank={i:p for p,i in enumerate(plain)}
    adj=dict.fromkeys(plain,0)
    tree={i:set() for i in plain}
    bags={}
    for row in a.rows:
        b=sum(1<<abs(t) for t in row)
        for i in map(abs,row):adj[i]|=b
    for i in plain:
        b=adj.pop(i)&~(1<<i)
        w.charge('incidence',1+b.bit_count(),2000000)
        bags[i]=set(ids(b))|{i}
        if b:
            j=min(ids(b),key=rank.get)
            tree[i].add(j)
            tree[j].add(i)
        for j in ids(b):adj[j]=(adj[j]|b)&~(1<<i)
    w['wide']=max(wide)
    w['edges']=u['edges']
    remaining=set(a.visible)
    result=[]
    def visit(root,depth):
        if depth>400:raise OverflowError('centroid')
        parent={root:None}
        order1=[root]
        for i in order1:
            w.charge('visits',1+len(tree[i]))
            for j in sorted(tree[i]):
                if j!=parent[i]:
                    assert j not in parent
                    order1.append(j)
                    parent[j]=i
        unvisited.difference_update(parent)
        count={i:int(i in remaining) for i in parent}
        for i in reversed(order1[1:]):count[parent[i]]+=count[i]
        n=count[root]
        if not n:return
        def largest(i):
            return max([n-count[i]]+[count[j] for j in tree[i] if parent[j]==i])
        c=min(parent,key=lambda i:(largest(i),-len(tree[i]),i))
        assert largest(c)<=n//2
        w['depth']=max(w['depth'],depth)
        new=bags[c]&remaining
        result.extend(sorted(new,key=rank.get,reverse=True))
        remaining.difference_update(new)
        for j in sorted(tree[c]):
            tree[j].remove(c)
            visit(j,depth+1)
    unvisited=set(plain)
    for i in plain:
        if i in unvisited:visit(i,0)
    assert len(result)==len(set(result))==len(a.visible) and not remaining
    if mode=='leaf':result.reverse()
    return [i for i in seq if i not in a.visible]+result,dict(w)
def solve(key,args,adjacent,yes=set(),no=set()):
    gc.collect()
    memory()
    a=Reform(args)
    seq,w=plan(a,adjacent)
    print("plan",key,adjacent,w)
    z=Replan(seq)
    try:
        buckets=z.prepare(a,seq,yes,no)
        hidden=z.w["nodes"]
        t=z.finish(buckets)
        print('ok',key,adjacent,sorted(yes),sorted(no),hidden,dict(z.w),t)
        if not yes and not no:
            ix=Nearest(*args)
            assert t[2:]==(ix.distance,ix.count)
            prior=Path(__file__).parent.parent/'peel745/scope.log'
            for s in prior.read_text().splitlines():
                if s.startswith('ok '+str(key)+' '):assert t==ast.literal_eval(s[s.rindex('('):])
        return t
    except (OverflowError,RecursionError) as e:
        print('unknown',key,adjacent,z.phase,z.last,str(e),dict(z.w))
        return 'unknown'

sample=['double',((8,0),0),((8,0),8),((16,0),5),((16,0),7)]
if __name__=='__main__':
    for key,args in cases():
        if key in sample:
            for mode in ['base','centroid','leaf']:solve(key,args,mode)
