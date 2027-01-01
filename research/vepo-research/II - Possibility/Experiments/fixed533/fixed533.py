from canonical532 import *
from both531 import reduce,graph,min_fill,compile_index,TREE
from math import log2,prod
from functools import cache
from itertools import product
from pathlib import Path
def conditions(d,V,steps):
    @cache
    def neg(q):
        if q<2:return 1-q
        i,l,h=d.nodes[q]
        return d.make(i,neg(l),neg(h))
    prior={}
    out=[]
    for t,R in steps:
        z=neg(V[abs(t)])
        triggers=[]
        for row in R:
            q=z
            for j in row:
                if -j in prior:q=d.apply(q,V[abs(j)])
                q=d.apply(q,d.literal(-j))
                if not q:break
            if q:triggers.append(row)
        if not triggers:prior[t]=True
        out.append((t,triggers))
    return out

def encode(O,A,F,steps,limit=50):
    O=set(O)
    n=max(O)
    aux={}
    rules=set()
    def add(*row):
        if not any(-i in row for i in row):rules.add(tuple(sorted(set(row))))
    for c in F:add(*c)
    def witness(row):
        nonlocal n
        if len(row)==1:return -row[0]
        if row not in aux:
            n+=1;O.add(n)
            aux[row]=n
            for j in row:add(-n,-j)
            add(n,*row)
        return aux[row]
    for t,R in steps:
        g=A[abs(t)]
        if prod(map(len,R))<=limit:
            for Y in product(*R):add(g,-t,*(-j for j in Y))
        else:
            add(g,-t,*(witness(c) for c in R))
    return O,sorted(rules)

def setup():
    check()
    S,F,O,G,A=source()
    _,_,d,V=derive()
    steps,live=plan(S,F,d,V,Work(),True)
    assert not live
    rows=conditions(d,V,steps)
    print('supports',len(steps),sum(map(lambda t:len(t[1]),steps)),sum(bool(R) for _,R in rows),sum(len(R) for _,R in rows),len(d.nodes),len(d.ops))
    O,F=encode(O,A,F+G,rows)
    print('fixed',len(O),len(F))
    return O,F

def attempt(O,F,path,w):
    res=reduce(F,path,w)
    if res is None:return 0
    fixed,R=res
    V=O-fixed
    order,width=min_fill(graph(V,R),w)
    print('width',path,len(V),max(width),order[-8:])
    return compile_index(V,R,order,w)[0]

def main():
    O,F=setup()
    for p in [(900,1326,1787),(-900,2109,2152)]:
        w=Work()
        try:print('count',log2(attempt(O,F,p,w)))
        except OverflowError as e:print('abort',e)
        finally:print(dict(w))
if __name__=='__main__':main()
