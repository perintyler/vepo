from basis492 import *
import subprocess,re,hashlib

class Diagram:
    def __init__(self,L):
        self.L=L
        self.rows=[None,None]
        self.index={}
        self.memo={}
    def node(self,k,a,b):
        if a==b:return a
        key=k,a,b
        if key not in self.index:
            self.L.charge('records',1,400000)
            self.index[key]=len(self.rows)
            self.rows.append(key)
        return self.index[key]
    def nonzero(self,row):
        self.L.charge('signed',1+len(row))
        if not row:return 0
        c=row.get(0,0)
        if c+sum(v for m,v in row.items() if m and v<0)>0 or c+sum(v for m,v in row.items() if m and v>0)<0:return 1
        union=reduce(or_,row,0)
        k=union&-union
        assert k
        low={m:v for m,v in row.items() if not m&k}
        high=low.copy()
        for m,v in row.items():
            if m&k:high[m^k]=high.get(m^k,0)+v
        return self.node(k,self.nonzero(low),self.nonzero({m:v for m,v in high.items() if v}))
    def join(self,a,b):
        if a==b or not b:return a
        if not a:return b
        if a==1 or b==1:return 1
        key=min(a,b),max(a,b)
        if key not in self.memo:
            self.L.charge('records',1,400000)
            k,u,v=self.rows[a]
            j,p,q=self.rows[b]
            if j<k:u=v=a
            if k<j:p=q=b
            self.memo[key]=self.node(min(k,j),self.join(u,p),self.join(v,q))
        return self.memo[key]
    def truth(self,q,x):
        while q>1:
            k,a,b=self.rows[q]
            q=b if k&x else a
        return q
    def fees(self,P):
        F=discover(P,self.L)
        C=Counter()
        for m,row in F.items():
            pieces=defaultdict(dict)
            for i,t,v in row:pieces[i][t]=v
            roots=[self.nonzero(r) for r in pieces.values()]
            for q in roots:C[q]+=4
            root=reduce(self.join,roots,0)
            C[root]+=3+2*m.bit_count()
        C.pop(0,None)
        return C
    def sat(self,C,detail=False):
        live=set(C)-{0,1}
        for v in reversed(range(2,len(self.rows))):
            if v in live:
                k,a,b=self.rows[v]
                if a>1:live.add(a)
                if b>1:live.add(b)
        if not live:return C[1],0
        scope=sorted({self.rows[q][0] for q in live})
        name={k:'a'+str(i) for i,k in enumerate(scope)}
        text=['(declare-const '+v+' Bool)' for v in name.values()]
        for v in sorted(live):
            k,a,b=self.rows[v]
            x=name[k]
            text.append(f'(declare-const n{v} Bool)')
            for o,u in [(x,a),('(not '+x+')',b)]:
                if u:
                    neg='' if u==1 else f'(not n{u})'
                    text.append(f'(assert (or {o} {neg} n{v}))')
        for q,w in sorted(C.items()):
            if q>1:text.append(f'(assert-soft (not n{q}) :weight {w})')
        text+=['(check-sat)','(get-objectives)','(get-value ('+' '.join(name.values())+'))','(get-info :all-statistics)']
        src='\n'.join(text)+'\n'
        self.L.charge('bytes',len(src))
        if detail:print('encode',len(scope),len(live),len(C),C[1],len(src),hashlib.sha256(src.encode()).hexdigest(),flush=True)
        result=subprocess.run(['z3','-in','-memory:256','rlimit=40000000'],input=src,capture_output=True,text=True)
        out=result.stdout
        stats=dict(re.findall(r':(rlimit-count|sat-conflicts|sat-decisions|maxsat-cores)\s+(\d+)',out))
        if detail:print('status',result.returncode,out.splitlines()[0],stats,result.stderr[:150],flush=True)
        if result.returncode or not out.startswith('sat\n'):return None
        objective=C[1]+int(re.search(r'\(objectives\s+\(\s*(\d+)\)',out)[1])
        vals=dict(re.findall(r'\((a\d+) (true|false)\)',out))
        x=sum(k for k in scope if vals[name[k]]=='true')
        assert objective==sum(w*self.truth(q,x) for q,w in C.items())
        return objective,x

def main():
    W,A,L=Work(),Work(),Work()
    P=scores(sys.argv[1],W,A)
    origin=611001561649754259943607527477834775100791199
    R=convert(P,origin,L)
    assert measure(R,L)[0]==34476
    d=Diagram(L)
    try:
        C=d.fees(R)
        print('diagram',len(d.rows),len(C),C[1],dict(L),flush=True)
        rng=Random(493)
        for x in [0,(1<<151)-1]+[rng.getrandbits(151) for _ in range(4)]:
            assert sum(w*d.truth(q,x) for q,w in C.items())==measure(convert(P,x^origin,L),L)[0]
        z=d.sat(C,True)
        if z:
            value,x=z
            solution=measure(convert(P,origin^x,L),L)
            assert solution[0]==value
            print('optimum',solution,origin^x)
    except OverflowError as e:print('cap',str(e))
    finally:print(dict(L))
if __name__=='__main__':main()
