from run622 import *
import agree624
def setup(limit=14,extra=56):
    install(0,extra,limit)
    policy.search=agree624.search
if __name__=='__main__':
    setup()
    run([56])
