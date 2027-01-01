from driver624 import *
import regret624
if __name__=='__main__':
    setup()
    policy.search=regret624.search
    run([56])
