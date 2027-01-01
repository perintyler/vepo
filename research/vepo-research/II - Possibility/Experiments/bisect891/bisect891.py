from masks890 import *
from fractions import Fraction
E=Path(__file__).parent

def priorities(V,rows,visible,w,mode):
    g={i:set() for i in V}
    for c in rows:
        w.charge('projected',len(c)**2,2000000)
        q=set(map(abs,c))
        for i in q:g[i]|=q-{i}
    def components(s):
        s=set(s)
        parts=[]
        while s:
            todo=[min(s)]
            s.remove(todo[0])
            for i in todo:
                w.charge('partition',1+len(g[i]))
                new=g[i]&s
                s-=new
                todo.extend(new)
            parts.append(set(todo))
        return parts
    for part in components(V-visible):
        nbr=set().union(*(g[i] for i in part))&visible
        w.charge('projected',len(nbr)**2,2000000)
        for i in nbr:g[i]|=nbr-{i}
    for i in visible:g[i]&=visible
    result=dict.fromkeys(V,0)
    def walk(s,d):
        if d>200:raise OverflowError('separator depth')
        if len(s)<=12:
            for i in s:result[i]=d
            return
        a={i:g[i]&s for i in s}
        n=len(s)
        size=n+sum(map(len,a.values()))
        def bfs(v):
            w.charge('bfs',size)
            dist={v:0}
            todo=[v]
            parent={}
            for i in todo:
                for j in sorted(a[i]):
                    if j not in dist:
                        parent[j]=i
                        dist[j]=dist[i]+1
                        todo.append(j)
            return dist,todo,parent
        def traffic():
            score=Counter()
            for j in range(min(8,n)):
                _,seq,p=bfs(sorted(s)[j*n//8])
                mass=Counter()
                for i in reversed(seq[1:]):
                    score[i]+=mass[i]
                    mass[p[i]]+=1+mass[i]
            return {max(s,key=lambda i:(score[i],len(a[i]),-i))}
        def cover(L):
            w.charge('cuts',size)
            cross={i:(a[i]-L if i in L else a[i]&L) for i in s}
            cut=set()
            while True:
                w.charge('sweep',n)
                v=max(s,key=lambda i:(len(cross[i]),len(a[i]),-i))
                if not cross[v]:return cut
                for i in cross[v]:cross[i].remove(v)
                cross[v].clear()
                cut.add(v)
        def nested():
            orders=[sorted(s)] if mode=='id' else []
            if mode=='bfs':
                for x in [min(s),max(s),max(s,key=lambda i:(len(a[i]),-i))]:
                    u=bfs(x)[1][-1]
                    f,seq,_=bfs(u)
                    h=bfs(seq[-1])[0]
                    orders.append(sorted(s,key=lambda i:(f[i]-h[i],f[i],i)))
            def score(c):
                big=max(map(len,components(s-c)))
                return Fraction(len(c),n-big),len(c),big,sorted(c)
            return min((cover(set(seq[:j*n//8])) for seq in orders for j in range(1,8)),key=score)
        C=traffic() if mode=='path' else nested()
        require(C and C<s)
        if d==0 and n>w['largest']:
            w.update({'rootsize':len(C)})
            w['largest']=n
        for i in C:result[i]=d
        for part in components(s-C):walk(part,d+1)
    for part in components(visible):walk(part,0)
    return result

class Nested(Masks):
    def solve(self,V,rows,depth=0):
        self.priority=priorities(V,rows,self.visible,self.work,self.mode)
        return super().solve(V,rows,depth)
    def degree(self,j,R):
        return -self.priority[self.ids[j]],super().degree(j,R)
def checks():
    def run(n,rows):
        V=set(range(1,n+1))
        return Nested(Circuit(Budget()),V,Counter()).solve(V,rows)
    try:run(9,[tuple(range(1,10))])
    except OverflowError as exc:assert str(exc)=='mask arity'
    else:assert False
    for rows in [[(1,2),(1,2,3),(1,2,4)], [(-4,1,2),(-3,1,2),(1,2)]]:
        c=Circuit(Budget())
        e=Nested(c,set(range(1,5)),Counter()).solve(set(range(1,5)),rows)
        assert c.finish(e)=={0:12}

if __name__=='__main__':
    Nested.mode=sys.argv[1]
    key=int(sys.argv[2])
    z,_,_,_,_,a,b=next(s for s in specs() if s[0]['key']==key)
    r=dict(key=key,tag=Nested.mode)
    checks()
    with patch('route_branch.Compiler',Nested):
        r['test']=test('degree')
        try:run_query(z,b,r)
        except (ValueError,OverflowError,RuntimeError) as exc:r['error']=error(exc)
    print(json.dumps(r,sort_keys=True))
