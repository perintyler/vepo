from collections import Counter
from functools import cache
import resource,sys
def solve(rows,E,V,F,w):
    # row is (free prices, ordered paid prices)
    n=len(rows)
    nodes=[(),()]
    unique={}
    table=[]
    upper=[[1]*(E+1)]
    for free,paid in reversed(rows):
        prices=sorted(set(free+paid))
        best=upper[-1]
        choices=[]
        for k in range(len(paid)+1):
            for j in range(F+1):
                opt=[]
                for c in prices:
                    count=sum(t<=c for t in free+paid[j:k])
                    if count and (not opt or count>opt[-1][1]): opt.append((c,count))
                choices.append(tuple(opt))
        table.append(choices)
        upper.append([max(x*best[b-c] for c,x in choices[-1-F] if c<=b) for b in range(E+1)])
    table.reverse()
    upper.reverse()
    def guard():
        if w['compiled']>150000 or w['intersect']>250000 or len(nodes)>180000 or w['edges']>2500000 or w['ops']>5000000 or w['labels']>10**6 or sum(w[k] for k in ('compiled','intersect','quantify','advance'))>5000000: raise OverflowError(w)
        if (w['compiled']+w['advance']+w['intersect'])%1024==0:
            rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            if not sys.platform.startswith('darwin'): rss*=1024
            if rss>=220*1024**2: raise OverflowError('RSS')
    def mk(i,children,kind):
        ch=tuple(children)
        if all(x==0 for x in ch): return 0
        if all(x==1 for x in ch): return 1
        key=kind,i,ch
        if key not in unique:
            unique[key]=len(nodes)
            nodes.append(ch)
            w['edges']+=len(ch)
            w[kind]+=1
            guard()
        return unique[key]
    @cache
    def compile_at(i,front):
        w['compiled']+=1
        w['labels']+=len(front)
        guard()
        if not front: return 0
        if i==n: return 1
        @cache
        def transition(opts):
            w['advance']+=1
            w['ops']+=len(front)*len(opts)
            guard()
            best={}
            for e,v in front:
                for c,x in opts:
                    if c>e: break
                    need=(v+x-1)//x
                    if upper[i+1][e-c]>=need and best.get(e-c,V+1)>need:
                        best[e-c]=need
            out=[]
            for e in sorted(best,reverse=True):
                if not out or best[e]<out[-1][1]: out.append((e,best[e]))
            return compile_at(i+1,tuple(out))
        x=mk(i,(transition(opt) for opt in table[i]),'pre')
        transition.cache_clear()
        return x
    @cache
    def meet(i,a,b):
        if a==b or a==1: return b
        if b==1: return a
        if not a or not b: return 0
        w['intersect']+=1
        guard()
        return mk(i,(meet(i+1,min(x,y),max(x,y)) for x,y in zip(nodes[a],nodes[b],strict=True)),'post')
    @cache
    def robust(i,node,f):
        if node<2: return node
        w['quantify']+=1
        guard()
        out=[]
        for k in range(len(rows[i][1])+1):
            r=1
            for j in range(min(k,f)+1):
                v=robust(i+1,nodes[node][k*(F+1)+j],f-j)
                r=meet(i+1,min(r,v),max(r,v))
                if not r: break
            out.append(r)
        return mk(i,out,'post')
    @cache
    def opt(i,node):
        if node==0: return 10**9,()
        if node==1: return 0,(0,)*(n-i)
        return min((k+t,(k,)+a) for k,child in enumerate(nodes[node]) for t,a in [opt(i+1,child)])
    @cache
    def count(i,node):
        if not node: return 0
        if i==n: return 1
        if node==1: return (len(rows[i][1])+1)*count(i+1,1)
        return sum(count(i+1,c) for c in nodes[node])
    root=compile_at(0,((E,V),))
    compile_at.cache_clear()
    ans=[]
    for f in range(F+1):
        r=robust(0,root,f)
        ans.append((opt(0,r),count(0,r)))
    for fn in [count,opt,robust,meet]: fn.cache_clear()
    return ans
