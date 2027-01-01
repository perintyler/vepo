from pack621 import *
from diffuse622 import engine
import choice621c as policy

def install(sweeps,extra=56,limit=14):
    policy.layout=layout(extra)
    policy.bundle=pack(limit)
    policy.search=engine(sweeps)
    mixed_callers.optimize=policy.optimize

if __name__=='__main__':
    for s in [1,0]:
        print('sweeps',s)
        install(s)
        run([56])
