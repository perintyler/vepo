from moments729 import Moments,Reform,cases,memory,order,combine
from nearest_index import Nearest
from repair_rules import scope
from pathlib import Path
from collections import defaultdict
import ast,gc

def source_order(a,K,adjacent):
    original=order(a)[0]
    prefix=[i for i in original if i not in a.visible]
    first_child={}
    for j,(_,q,_) in enumerate(K):
        if len(scope(q))>1:
            for i in scope(q):first_child.setdefault(i,j)
    priority={}
    for j,t in sorted(a.channels.items()):
        v=abs(t)
        vs=scope(K[j][1])
        key=(j,1)
        if adjacent and len(vs)==1 and (i:=next(iter(vs))) in first_child:
            key=first_child[i],0
        priority[v]=min(priority.get(v,key),key)
    seq=prefix+sorted(priority,key=lambda i:(priority[i],i))
    assert set(seq)==set(original) and len(seq)==len(original)
    return seq

def solve(key,args,adjacent,yes=set(),no=set()):
    gc.collect()
    memory()
    a=Reform(args)
    seq=source_order(a,args[-1],adjacent)
    z=Moments(seq)
    try:
        buckets=z.prepare(a,seq,yes,no)
        hidden=z.w["nodes"]
        t=z.finish(buckets)
        print('ok',key,adjacent,sorted(yes),sorted(no),hidden,dict(z.w),t)
        if not yes and not no:
            ix=Nearest(*args)
            assert t[2:]==(ix.distance,ix.count)
            prior=Path(__file__).parent.parent/'moments729/scope.log'
            for s in prior.read_text().splitlines():
                if s.startswith('ok '+str(key)+' '):assert t==ast.literal_eval(s[s.rindex('('):])
        return t
    except (OverflowError,RecursionError) as e:
        print('unknown',key,adjacent,z.phase,z.last,str(e),dict(z.w))
        return 'unknown'

sample=['double','greedy',((8,0),0),((16,0),5),((16,0),7)]
if __name__=='__main__':
    for key,args in cases():
        if key in sample:
            for adjacent in (True,False):solve(key,args,adjacent)
