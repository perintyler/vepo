from reduce625 import *
from run622 import policy,pack,mixed_callers
import arc623,residual_search
from functools import partial
def config(extra,method=residual_search,linear=True,shrink=True):
    policy.layout=layout(extra)
    policy.bundle=pack(14)
    policy.search=method.search
    mixed_callers.optimize=partial(optimize,solver=policy.optimize,linear=linear,shrink=shrink)
if __name__=='__main__':
    for extra in [24,56,80]:
        print('extra',extra)
        config(extra,arc623)
        run([extra])
