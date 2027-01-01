"""Ordered byte transcripts over explicit choices, Python 3.13.12."""
from collections import Counter
from itertools import product
import random,json

def emit(rows,z):
    return ''.join(p[j] for p,j in zip(rows,z,strict=True))
def bands(rows,n):
    lo=[0];hi=[0]
    for p in rows:
        lo.append(lo[-1]+min(map(len,p)));hi.append(hi[-1]+max(map(len,p)))
    return [range(max(a,n-hi[-1]+b),min(b,n-lo[-1]+a)+1) for a,b in zip(lo,hi)]

def solve(rows,n,path,w,cut=0):
    q=len(path)
    tau=[[q,q] for _ in range(n)]
    for j in reversed(range(q)):
        i,b=path[j];tau[i][1-b]=j
    layers=bands(rows,n);w['vertices']+=sum(map(len,layers))
    arcs=[];f=[{0:q}];prev=[];nxt=[{} for _ in rows]
    for i,p in enumerate(rows):
        layer=[];dest={};pointer={}
        for a in layers[i]:
            for j,s in enumerate(p):
                w['attempt']+=1
                b=a+len(s)
                if b not in layers[i+1]:continue
                t=q
                for l,c in enumerate(s):t=min(t,tau[a+l][int(c)])
                w['bytes']+=len(s);w['arcs']+=1
                layer.append((a,j,b,t))
                v=min(f[-1].get(a,-1),t)
                if v>dest.get(b,-1):dest[b]=v;pointer[b]=(a,j)
        arcs.append(layer);prev.append(pointer);f.append(dest)
    def recover(i,a,j,b):
        left=[]
        for h in reversed(range(i)):
            a,c=prev[h][a];left.append(c)
        assert a==0
        out=left[::-1]
        if j is not None:out.append(j)
        for h in range(i+1,len(rows)):
            b,c=nxt[h][b];out.append(c)
        assert b==n
        w['witness_choices']+=len(out)
        return tuple(out)
    if f[-1].get(n,-1)<q:return None,{}
    if not q:return recover(len(rows),n,None,n),{}
    scores={n:q};branches={}
    for i in reversed(range(len(rows))):
        here={}
        for a,j,b,t in arcs[i]:
            v=min(t,scores.get(b,-1))
            if v>here.get(a,-1):here[a]=v;nxt[i][a]=(b,j)
            if cut<=t<q and t not in branches and f[i].get(a,-1)>=t and v>=t:
                branches[t]=recover(i,a,j,b)
        scores=here
    assert scores[0]==q
    return True,branches

def direct(rows,n,path,t,w):
    need={}
    for j,(i,b) in enumerate(path[:t+1]):
        bit=b^int(j==t)
        if need.setdefault(i,bit)!=bit:return False
    layers=bands(rows,n);ok={0}
    for i,p in enumerate(rows):
        dest=set()
        for a in ok:
            for s in p:
                w['direct_attempt']+=1
                b=a+len(s)
                if b not in layers[i+1]:continue
                for l,c in enumerate(s):
                    w['direct_bytes']+=1
                    if a+l in need and need[a+l]!=int(c):break
                else:dest.add(b)
        ok=dest
        if not ok:return False
    return n in ok

def divergence(text,path):
    return next((j for j,(i,b) in enumerate(path) if int(text[i])!=b),len(path))

def discover(rows,n,oracle,w,tiny):
    seed,_=solve(rows,n,[],w)
    pending=[] if seed is None else [(seed,())]
    out={}
    while pending:
        z,prefix=pending.pop()
        text=emit(rows,z);assert len(text)==n
        path,label=oracle(text);q=len(path)
        assert path[:len(prefix)]==prefix and path not in out and divergence(text,path)==q
        w['calls']+=1;w['tests']+=q;w['submitted']+=n
        out[path]=label,z
        _,kids=solve(rows,n,path,w,len(prefix))
        if tiny:
            assert set(kids)=={t for t in range(len(prefix),q) if direct(rows,n,path,t,w)}
        for t,child in kids.items():
            assert divergence(emit(rows,child),path)==t
            i,b=path[t]
            pending.append((child,path[:t]+((i,1-b),)))
            w['prefix_copy']+=t+1
    if tiny:
        check={}
        for z in product(*(range(len(p)) for p in rows)):
            text=emit(rows,z);w['all_vectors']+=1
            if len(text)!=n:continue
            path,label=oracle(text);check[path]=label;w['balanced']+=1
            matches=[k for k in out if divergence(text,k)==len(k)]
            assert matches==[path] and out[path][0]==label
        assert check=={p:x[0] for p,x in out.items()}
    return len(out)

def ov(A,B,w):
    h=len(A);d=len(A[0]);L=18+4*d;P=h*L;n=3*P+(2*h+3)*L
    pad=[('0','00')]*P
    rows=pad+[(x,) for x in '1111'+'0'*(L-4)]
    for a in A:
        rows.append(('0'*10,'00000100000'))
        rows.extend([(str(bit)+'000',) for bit in a])
        rows.append(('10000000','000010000'))
    rows.extend([(x,) for x in ('1'+'0'*(L-1))*(h+2)])
    rows.extend(pad)
    assert all(1<=len(p)<=2 and max(map(len,p))<=11 and min(map(len,p))>=1 and max(map(len,p))-min(map(len,p))<=1 for p in rows)
    def permits(i):
        block,r=divmod(i,L)
        if r<10:return r in (0,1,2,3,5)
        if r>=L-8:return r-L+8 in (0,2,5)
        j,l=divmod(r-10,4)
        return l in (0,2) or (l==1 and B[block%h][j]==0)
    F=P+(2*h+1)*L
    path=[(i,0) for i in range(F) if not permits(i)]+[(F,1)]
    base=emit(rows,[0]*(len(rows)-P)+[1]*P)
    assert len(base)==n and divergence(base,path)==len(path)
    final=len(path)-1
    _,kids=solve(rows,n,path,w,final)
    want=any(not any(x and y for x,y in zip(a,b)) for a in A for b in B)
    assert (final in kids)==direct(rows,n,path,final,w)==want
    if want:assert divergence(emit(rows,kids[final]),path)==final
    w['yes' if want else 'no']+=1

def main():
    rng=random.Random(301219);w=Counter()
    for _ in range(480):
        rows=[tuple(''.join(rng.choice('01') for _ in range(rng.randrange(4))) for _ in range(rng.randint(1,3))) for _ in range(rng.randint(0,6))]
        n=rng.choice([rng.randrange(10),sum(len(rng.choice(p)) for p in rows)])
        salt=rng.randrange(1<<20);depth=rng.randrange(11) if n else 0
        def adaptive(text):
            state=salt;path=[]
            for _ in range(depth):
                i=state%n;b=int(text[i]);path.append((i,b))
                state=(state*1664525+b*17+1013904223)&0xffffffff
                if state%11==0:break
            return tuple(path),state%5
        k=discover(rows,n,adaptive,w,True)
        w['empty']+=int(k==0);w['tiny']+=1
    print(json.dumps(w),flush=True)
    def linear(text):return tuple((i,int(x)) for i,x in enumerate(text)),text.count('1')
    def head(text):
        i=text.find('1')
        return tuple((j,int(x)) for j,x in enumerate(text[:i+1] if i>=0 else text)),i
    for name,rows,n,oracle in [
      ('all',[('0','1')]*8,8,linear),
      ('duplicates',[('0','0')]*128,128,linear),
      ('chain',[('0','1')]*64,64,head),
      ('plateau',[('0','00')]*128,192,linear),
      ('holes',[('','00')]*40,41,head),
      ('shift',[('','0')]*12+[('1',)]+[('','0')]*12,13,head)]:
        w=Counter();k=discover(rows,n,oracle,w,False)
        assert k=={'all':256,'duplicates':1,'chain':65,'plateau':1,'holes':0,'shift':13}[name]
        print(name,k,json.dumps(w),flush=True)
    w=Counter()
    for _ in range(120):
        h=rng.randint(1,3);d=rng.randint(1,4)
        def vectors():return [[rng.randrange(2) for _ in range(d)] for _ in range(h)]
        ov(vectors(),vectors(),w)
    print('ov',json.dumps(w))
if __name__=='__main__':main()
