from trial623 import *
import block623,residual_search,heapq
from itertools import chain
def pop_trace(module,kind):
    h=sha256()
    n=0
    def pop(queue):
        nonlocal n
        row=heapq.heappop(queue)
        cost,neg,state,bits=row
        x=state if kind==0 else tuple(chain.from_iterable(state))
        n+=1
        if n<=40000:h.update(str((cost,neg,x,bits)).encode())
        return row
    def observe(nodes,edges,order,start,work):
        module.heappop=pop
        try:return module.search(nodes,edges,order,start,work)
        finally:module.heappop=heapq.heappop
    return observe,lambda:(min(n,40000),h.hexdigest())
if __name__=='__main__':
    inv,K,laws,signed=instance621()
    for name,pay in [('base',{}),('mixed',signed)]:
        sig=[]
        for kind in [0,8]:
            install(0)
            block623.Store.size=8
            policy.search,trace=pop_trace(block623 if kind else residual_search,kind)
            w=Work()
            try:
                choose(inv,pay,work=w)
            except OverflowError as e:
                assert name=='mixed'
                print('limit',str(e))
            sig.append(trace())
            print(name,kind,sig[-1])
            gc.collect()
        assert sig[0]==sig[1]
