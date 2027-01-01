from scope356 import cases
from anchor358 import Work,breadth
from detour import valid,PLAN
from isolate339 import Solver,xlit,either
from collections import Counter
def units(R,seed,w):
    S=set(seed)
    while True:
        n=len(S)
        for c in R:
            w.charge("read",len(c))
            if S.intersection(c):continue
            T=[x for x in c if -x not in S]
            if not T:return None
            if len(T)==1:S.add(T[0])
        if len(S)==n:return S
def encode(V,R,u,v):
    rows=[f'(declare-const x{i} Bool)'for i in sorted(V)]
    rows.extend(f'(assert (not x{i}))'for i in [u,v])
    for c in R:
        for side in [0,1]:
            if any(abs(i)in {u,v}and (i>0)==bool(side)for i in c):continue
            rows.append('(assert '+either(xlit(i,set(),0)for i in c if abs(i)not in {u,v})+')')
            if not {u,v}.intersection(map(abs,c)):break
    return '\n'.join(rows)
def screen(L,R,H,w):
    out=[]
    for c in R:
        if len(c)!=2:continue
        u,v=-c[0],c[1]
        if breadth({u,v},L)<=2:continue
        w.charge('pairs',1)
        gate=units(R,{-u,v},w)
        assert gate
        Y={x for x in gate if abs(x)in H-{u,v}}
        if not Y:continue
        Z={x for x in Y if x not in units(R,{-u,-v},w) and x not in units(R,{u,v},w)}
        if Z:out.append((-len(Z),u,v,sorted(Z)))
    return sorted(out)
def search(L,R,C,rep):
    w=Work()
    H={abs(x)for t in PLAN for x in t}
    options=screen(L,R,H,w)
    print('screen',w,len(options),options[:12],flush=True)
    total=set()
    for _,u,v,Y in options[:12]:
        if set(map(abs,Y))<=total:continue
        with Solver()as s:
            s.add(encode(L,R,u,v))
            def probe(row,k):
                s.add('(push 1)\n(assert ((_ at-least '+str(k)+') '+' '.join(xlit(-x,set(),0)for x in row)+'))')
                status=s.check()
                print("case",u,v,len(row),k,status,s.used)
                if status=='sat':
                    A,_=s.values(L,set());B=A|{u,v}
                    X,T=[{i for i in rep if rep[i]in state}for state in (A,B)]
                    assert not A&{u,v}and valid(X,C)and valid(T,C)
                    must={abs(x)for x in Y if (x>0)!=(abs(x)in A)}
                    assert len(must.intersection(map(abs,row)))>=k
                    total.update(must)
                    print('forced',u,v,sorted(must),hex(sum(1<<i for i in X)),flush=True)
                s.add('(pop 1)')
                return status
            for k in reversed(range(1,len(Y)+1)):
                if probe(Y,k)!='unsat':break
            while row:=[x for x in Y if abs(x)not in total]:
                if probe(row,1)!='sat':break
    print("union",sorted(total),sorted(H-total))
if __name__=='__main__':
    key,V,C,rep,R,L,*_=next(row for row in cases()if row[0]=='global'and len(row[1])==2183)
    search(L,R,C,rep)
