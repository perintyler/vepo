from peel339 import *
import shutil,subprocess,re
def combine(op,terms):
    ts=list(terms)
    if not ts:return 'true' if op=='and' else 'false'
    if len(ts)==1:return ts[0]
    return '('+op+' '+' '.join(ts)+')'
def either(ts):return combine('or',ts)
def both(ts):return combine('and',ts)
def inv(x):return '(not '+x+')'
def delta(i):return 'd'+str(abs(i))
def xlit(i,U,side):
    k=abs(i)
    q=('y' if side and k in U else 'x')+str(k)
    return q if i>0 else inv(q)
def encode(V,C,L,U,threshold):
    rows=[]
    def add(t):rows.append('(assert '+t+')')
    for v in sorted(V):
        for name in ('xyd' if v in U else 'x'):
            rows.append(f'(declare-const {name}{v} Bool)')
        if v in U:add(f'(= d{v} (xor x{v} y{v}))')
    for side in [0,1]:
        demands=defaultdict(list)
        for c in C:
            literals={i:xlit(i,U,side)for i in c}
            add(either(literals.values()))
            if sum(abs(i) in U for i in c)<2:continue
            for i in c:
                if abs(i) in U:
                    demands[abs(i)].append(both(v if i==j else inv(v)for j,v in literals.items()))
        for v in sorted(U):add(f'(=> d{v} '+either(demands[v])+')')
    paths=defaultdict(list)
    for v in sorted(U):
        for p in L[v]:paths[p].append(delta(v))
    add('((_ at-least '+str(threshold)+') '+' '.join(either(r)for p,r in sorted(paths.items()))+')')
    return '\n'.join(rows)
class Solver:
    def __init__(self):
        exe=shutil.which("z3")
        assert sha256(Path(exe).read_bytes()).hexdigest()=='c6a2d7cf5387b5c8352699952a3d9527351aeddc8df30284ab7fad0afde62a70'
        self.p=subprocess.Popen([exe,'-in'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        self.used=self.size=0
    def ask(self,s):
        self.p.stdin.write(s+'\n(echo "end")\n');self.p.stdin.flush()
        lines=[]
        while True:
            line=self.p.stdout.readline().strip()
            if line=='end':return ' '.join(lines)
            assert line and 'error'not in line,line
            lines.append(line)
    def add(self,s):
        self.size+=len(s)
        if self.size>=8*1024**2:raise OverflowError("size")
        assert not self.ask(s)
    def check(self):
        if self.used>7990000:return 'unknown'
        ans=self.ask(f'(set-option :rlimit {7990000-self.used})\n(check-sat)\n(get-info :all-statistics)')
        self.used=int(re.search(r':rlimit-count\s+([0-9]+)',ans)[1])
        return ans.split()[0]
    def values(self,V,U):
        names=['x'+str(i)for i in sorted(V)]+['d'+str(i)for i in sorted(U)]
        reply=self.ask('(get-value ('+' '.join(names)+'))')
        d={k for k,v in re.findall(r'\(([xd]\d+) (true|false)\)',reply)if v=='true'}
        assert len(re.findall(r'\(([xd]\d+) (true|false)\)',reply))==len(names)
        X={i for i in V if 'x'+str(i)in d}
        D={i for i in U if 'd'+str(i)in d}
        return X,X^D
    def __enter__(self):
        self.add('(set-logic QF_FD)\n(set-option :memory_max_size 320)')
        return self
    def __exit__(self,*args):
        self.p.stdin.write('(exit)\n');self.p.stdin.flush()
        assert self.p.wait()==0
def isolated(X,Y,C):
    def valid(S):return all(any((abs(i)in S)==(i>0)for i in row)for row in C)
    return all(valid(S) and all(not valid(S^{v})for v in X^Y)for S in (X,Y))
def graphs(X,Y,C,w):
    D,R=project(X,Y,C,w)
    lo={i:set()for i in D}
    hi={i:set()for i in D}
    for A,B in R:
        if len(A)==len(B)==1:lo[A[0]].add(B[0])
        for x in A:hi[x].update(B)
    return lo,hi
if __name__=='__main__':
    _,_,_,V,C,L=data()
    w=Work()
    U,_=peel(V,C,w)
    with Solver()as s:
        s.add(encode(V,C,L,U,9))
        status=s.check()
        print("result",status,s.used,s.size,flush=True)
        if status=='sat':
            X,Y=s.values(V,U)
            assert files(X^Y,L)>=9 and isolated(X,Y,C)
            A,B=graphs(X,Y,C,w)
            print("delta",len(A),files(A,L),sizes(A,L,w)[:12],sizes(B,L,w)[:12],w)
            print("D",sorted(A))
