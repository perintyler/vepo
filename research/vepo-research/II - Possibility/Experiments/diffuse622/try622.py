from run622 import *
from both622 import engine
if __name__=='__main__':
    for s in [2,4]:
        install(s)
        print('sweeps',s)
        policy.search=engine(s)
        run([56])
