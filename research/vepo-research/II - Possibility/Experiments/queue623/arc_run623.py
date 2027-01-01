from trial623 import *
import arc623
if __name__=='__main__':
    for lim in (14,8):
        print('pack',lim)
        install(0,56,lim)
        policy.search=arc623.search
        run([56])
