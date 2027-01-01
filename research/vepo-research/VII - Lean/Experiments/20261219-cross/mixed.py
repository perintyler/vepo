from search import U,valid
import search


def cases(t,k,rem,used=0):
    if k<2:
        yield ()
        return
    for n in range(min(rem//k,U(t,k)-used)+1):
        for p in cases(t,k-1,rem-n*k,used+n):
            yield p+(k,)*n


for t in range(1,7):
    done=0
    for xs in cases(t,t+1,2**t):
        if not valid(t,xs):
            print("obstruction",t,xs,search.steps)
            break
        done+=1
    print(t,done,search.steps)
