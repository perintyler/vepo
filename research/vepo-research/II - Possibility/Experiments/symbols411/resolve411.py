from length411 import *
def resolve(d,c,pending):
    work=budgets()
    work[0]=Counter()
    rows=[]
    for k in sorted(d):
        if not d[k] or not (k in pending or (k>64 and set(c[k])-d[k])):continue
        assert k<=128
        words=tuple(sorted(d[k]))
        result=[]
        for m in ("front","back",1,2,0):
            t=learn(words,c[k],m,work[m])
            check_tree(words,t,set(range(k)))
            result.append(evaluate(t,words,c[k]))
        print(k,result)
        if k>64:rows.append(result)
    print("long",list(map(sum,zip(*rows))))
    print("work",{str(k):dict(v) for k,v in work.items()})
if __name__=="__main__":
    for (d,c),pending in zip(acquire(sys.argv[1]),[(4,),(4,6,7)]):
        resolve(d,c,pending)
