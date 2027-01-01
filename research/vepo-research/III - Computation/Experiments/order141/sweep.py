from ordering import compile_order,Counter,CycleError
from plan import ct
cost=Counter()
for k in range(1,8):
    for p in range(max(k,2),15):
        try:
            order=compile_order(p,k,cost)
            print('ok',p,k,len(order),cost,flush=True)
        except CycleError as exc:
            print('cycle',p,k,exc.args[1],cost,flush=True)
    print('end',k,ct,cost,flush=True)
