from trial623 import *
import block623
if __name__=='__main__':
    for k in [4,8]:
        print('blocks',k)
        block623.Store.size=k
        install(0)
        policy.search=block623.search
        run([56])
