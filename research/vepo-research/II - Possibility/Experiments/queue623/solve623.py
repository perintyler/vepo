from trial623 import *
import tight623
if __name__=='__main__':
    install(0)
    policy.search=tight623.search
    run([56])
