from lift import *
class Relative(Back):
    def relative(self,r,g,m,primary):
        blocked={r}
        q=[r]
        while q:
            u=q.pop()
            for v,t in g[u]:
                if not t and v not in blocked:
                    blocked.add(v);q.append(v)
        parents=[[] for _ in g]
        for u,edges in enumerate(g):
            if u in blocked:continue
            for v,t in edges:
                if v not in blocked:
                    parents[v].append((u,1 if not t else self.mk(abs(t),int(t<0),int(t>0))))
        E=[0]*len(g)
        inv={0:1,1:0}
        def negate(a):
            if a not in inv:
                i,l,h=self.node[a]
                inv[a]=self.mk(i,negate(l),negate(h))
            return inv[a]
        for j,a in enumerate(primary):
            if a==1:continue
            seed=negate(a)
            col=[seed if x>>j&1 else 0 for x in m]
            q=deque(i for i,x in enumerate(col) if x)
            done=[0]*len(col)
            while q:
                u=q.popleft()
                if done[u]==col[u]:continue
                y=done[u]=col[u]
                assert u not in blocked
                E[u]|=1<<j
                for v,x in parents[u]:
                    self.visits+=1
                    if self.visits>8000000:raise OverflowError('edge budget')
                    if col[v]==seed:continue
                    val=self.op(col[v],self.op(y,x,False),True)
                    if val!=col[v]:
                        col[v]=val
                        q.append(v)
        return E

def run(tag,name,folder):
    g,rows,n=inputs(base/'moment88',tag)
    r=next(i for i,v in enumerate(rows) if v[0]==name)
    d=Relative(n)
    m=[v[1] for v in rows]
    print(tag,name,r)
    try:
        a=d.reach(r,g,m)
        H=sum(1<<i for i,v in enumerate(a) if v==1)
        size,rem=divmod(d.count(a),1<<n)
        assert not rem
        print('primary',H.bit_count(),size,*d.stats(),flush=True)
        E=d.relative(r,g,m,a)
        assert all(not e&~b[3] and not e&H for e,b in zip(E,rows))
        if tag!='021':
            h,q,old=json.loads((base/f'lift90/{tag}.json').read_bytes())
            assert h==H and E==[e for e,f,p in q]
        F=[H&~v[3] for v in rows]
        constraints=Counter((e,f) for e,f in zip(E,F) if e)
        print('exceptions',len(constraints),sum(map(bool,E)),Counter(e.bit_count() for e in E))
        bad=[(rows[i][0],e.bit_count(),F[i].bit_count(),i) for i,e in enumerate(E) if e.bit_count()>F[i].bit_count()]
        print('bad',len(bad),bad[:8])
        w=Counter()
        linear=design(H,constraints,w)
        print('linear',linear is not None,w)
        (folder/f'{tag}{name}.json').write_text(json.dumps([size,H,E,F,linear]))
    except OverflowError as exc:print('abstain',exc)
    print('work',*d.stats(),flush=True)
if __name__=='__main__':
    run('021','run_cli',Path(sys.argv[1]))
    for tag in ['021','604','513','615','402']:run(tag,'main',Path(sys.argv[1]))
