from native487 import *
from empty489 import Decisions
from spelling_roots import polynomial
from spelling_program import emit
from verify497 import replay
import spelling_program

class Codes:
    def __init__(self):
        self.nodes={}
    def build(self,m,R,x=0):
        if not m:return R[x]
        k=m&-m
        a=self.build(m^k,R,x)
        b=self.build(m^k,R,x|k)
        if a==b:return a
        return self.nodes.setdefault((k.bit_length()-1,a,b),-1-len(self.nodes))
    def finish(self,a):
        def address(v):return v if v>=0 else len(a['pos'])-1-v
        a['program']=[address(x) for x in a['program']]
        for i,u,v in self.nodes:
            a['flag'].append(i)
            a['lo'].append(address(u))
            a['hi'].append(address(v))

def compiling(ts,models,menus,count,W,origin):
    a=defaultdict(list)
    policy=Decisions(a,ts,models,True,W)
    codes=Codes()
    a["orientation"]=[(origin>>j)&1 for j in range(count)]
    terms=defaultdict(list)
    for n in range(max(ts)+1):
        a['roots'].append(len(a['rootpos']))
        if n not in ts:
            a['alive'].append(0)
            continue
        M,t=models[n],ts[n]
        neg=reduce(or_,(u for u,v in M.logic.values()),0)
        pos=reduce(or_,(v for u,v in M.logic.values()),0)
        c=0
        if not t.fixed and not neg&pos:
            c=len(a['clause'])
            for k in bits(neg|pos):a['literal'].append(2*(k.bit_length()-1)+int(bool(k&pos)))
            a['clause'].append(len(a['literal']))
        a['alive'].append(c)
        for i in menus[n]:
            j=len(a['rootpos'])
            a['rootpos'].append(i)
            a['first'].append(len(a['label']))
            free=((1<<n)-1)^(1<<i)
            P=polynomial([(m,{x:r[x^(origin&m)] for x in r}) for m,r in M.roots[i]],W)
            initial=t.mass+sum(r[0] for m,r in M.roots[i])
            assert initial==t.mass+sum(w for m,w in P.items() if m&origin==m)
            a['initcost'].append(initial)
            P.pop(0,None)
            assert t.mass*n<1<<32
            for m,v in sorted(P.items()):terms[m].append((j,v))
            for byte,m,_,tab in M.details[i]:
                a['label'].append(byte)
                policy.bucket(a,n,t.columns[i][byte])
                sample=t.columns[i][byte]&t.sample
                R={}
                W.charge('rows',len(tab),2000000)
                for x,d in tab.items():
                    r=sample&~d
                    q=policy.build(t,d,r,free)
                    policy.verify(t,d,r,free,q)
                    R[x]=q or 1
                a['program'].append(codes.build(m,R))
    a['roots'].append(len(a['rootpos']))
    a['first'].append(len(a['label']))
    links=[[] for i in range(count)]
    for i,(m,row) in enumerate(terms.items()):
        a['fan'].append(len(a['owner']))
        a['degree'].append((m&~origin).bit_count())
        for b in bits(m):links[b.bit_length()-1].append(i)
        for j,v in row:
            a['owner'].append(j)
            a['change'].append(2*abs(v)+int(v<0))
    a['fan'].append(len(a['owner']))
    for row in links:
        a['updates'].append(len(a['product']))
        a['product'].extend(row)
    a['updates'].append(len(a['product']))
    policy.finish(a)
    codes.finish(a)
    for k in ['flag','lo','hi','product','degree','owner','change']:a.setdefault(k,[])
    src,size=emit(a)
    base=Path(spelling_program.__file__).with_name('spelling_runtime.h').read_text()
    assert src.endswith(base)
    src=src.removesuffix(base)+'#define LIMIT '+str(policy.limit)+'\n#define POST 1\n'+Path(__file__).with_name('orient497.h').read_text()
    costs=[sum(a['fan'][k+1]-a['fan'][k] for k in row) for row in links]
    print('support',len(terms),sum(map(len,links)),len(a['owner']),max(map(len,links)),max(costs),sum(costs),'dd',len(codes.nodes))
    return src,size,a,costs.index(max(costs)),max(costs)

def main():
    L,W,A=Work(),Work(),Work()
    names,data0,fixed,ts,M,base,out=plans(sys.argv[1],L,W,A)
    print(dict(L),dict(W),dict(A),flush=True)
    menus={n:[i for i in range(n) if mask>>i&1] for n,mask in base.items()}
    scope=reduce(or_,(m.optional for m in M.values()),0)
    for origin in [0,scope,611001561649754259943607527477834774563920287]:
        test(ts,M,menus,names,data0,fixed,origin,scope)
def test(ts,M,menus,names,data0,fixed,origin,scope):
    U,V=Work(),Work()
    src,size,a,pivot,expected=compiling(ts,M,menus,len(names),U,origin)
    print('program',size,sha256(src.encode()).hexdigest(),dict(U),flush=True)
    print('arrays',splits(a),flush=True)
    state=replay(scope^origin,pivot,expected,0,src,ts,names,data0,fixed,menus,V)
    print('state',state,dict(V))
if __name__=='__main__':main()
