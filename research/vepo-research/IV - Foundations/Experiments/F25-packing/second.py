from ranks import *
charged['prior-rank']=6*33*33
charged['guard']=45000
for t in range(1,6):
    fails=[]
    for size in range(1,(1<<t)+1):
        for x in parts(size,t+1):
            tick("test")
            if rank_ok(t,x) and all(j<=U(t,k) for j,k in enumerate(x,1)) and not solve(t,x):
                fails.append(x)
                if len(fails)==3:
                    break
        if fails:
            break
    print("failed",t,fails,charged.total()-45000)
