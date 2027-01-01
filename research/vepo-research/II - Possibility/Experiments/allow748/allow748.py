from nearest_budget import *
from nearest_index import Nearest,IndexWork,graded_order,compile_buckets,reduce_formula
from live725 import memory
from scope719 import cases
from pathlib import Path
import gc,ast

class Budget(IndexWork):
    def charge(self,key,n,limit=40000000):
        if key in ("nodes","budget","installed") and self[key]//2048!=(self[key]+n)//2048:memory()
        super().charge(key,n,limit)

def mark(variables, cap, top, rows, work):
    """Emit forbidden subsets for small constraints and prefix thresholds otherwise."""
    variables = sorted(variables)
    require(type(cap) is int and cap >= 0)
    if cap > len(variables):
        return top,None

    def add(*terms):
        work.charge("budget", len(terms), 2000000)
        rows.add(frozenset(terms))

    prev = []
    for i in variables:
        curr = []
        for j in range(min(len(prev)+1, cap)):
            top += 1
            if top >= TRUE:
                raise OverflowError("threshold variable limit")
            if j < len(prev):
                add(-prev[j], top)
            if j:
                add(-prev[j-1], -i, top)
            else:
                add(-i, top)
            curr.append(top)
        if len(prev) == cap:
            add(-prev[-1], -i)
        prev = curr
    return top,prev[-1]



def solve(args,w,blocks=True):
    ix=Nearest(*args)
    if not ix.count:return 0,0
    physical,rows,flags,payments,top=encode(*args[:4],ix.obs,w)
    fixed,tail=simplify_units(physical,w)
    outside=payments-set(map(abs,fixed))
    if blocks:
        active=reachable(frozenset(map(frozenset,tail)),w)
        minimum=optimizer(payments,w)
        total=len(payments&fixed)
        for part in components(active,w):
            local={abs(t) for c in part for t in c}&payments
            assert local<=outside
            outside-=local
            b=minimum(part)
            total+=b
            top,flag=mark(local,b+1,top,rows,w)
            if flag:outside.add(flag)
        assert total==ix.distance
        cap=1
    else:cap=ix.distance+1-len(fixed&payments)
    w['slack']=len(outside)
    if len(outside)>cap and cap*(len(outside)-cap)>16000:raise OverflowError('counter width guard')
    top=at_most(outside,cap,top,rows,w)
    simple,visible,fixed,expand=reduce_formula(rows,flags,w)
    seq=graded_order(simple,visible,expand,w)
    n,_,_=compile_buckets(simple,seq,visible,w)
    assert n>=ix.count
    return ix.count,n-ix.count

def trial(key,args):
    prior=Path(__file__).parent.parent/'slack739/scope.log'
    values=set()
    for line in prior.read_text().splitlines():
        if line.startswith("ok "+str(key)+" 2 "):values.add(ast.literal_eval(line[len("ok "+str(key)+" 2 "):].split(")")[0]+")")[1:3])
    for mode in (True,False):
        gc.collect()
        w=Budget()
        try:
            value=solve(args,w,mode)
            values.add(value)
            print("ok",key,mode,value,dict(w))
            assert len(values)==1
        except (OverflowError,RecursionError) as e:print('unknown',key,mode,str(e),dict(w))
if __name__=='__main__':
    for key,args in cases():
        if key in ['double','greedy',((8,0),0),((16,0),5),((16,0),7),((80,64),5),((32,24),7)]:trial(key,args)
