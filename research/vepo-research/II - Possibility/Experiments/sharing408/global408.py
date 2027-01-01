from hints408 import *
names,pre=assemble(sys.argv[1])
for i,g in enumerate(paired(names,sys.argv[1])[:2]):
    fail=test(g)
    b=Counter()
    def feasible(q):
        for k,e in fail:
            pool=defaultdict(list)
            for row in g[k,e]:
                pool[row[0]&q].append(row)
            if any(gap(e,a,b) for a in pool.values()):
                return False
        return True
    if i==0:
        assert feasible(1<<50)
    else:
        for x,y in combinations([52,70,80],2):
            q=(1<<50)|(1<<x)|(1<<y)
            print(x,y,feasible(q),feasible(q|(1<<42)))
    print("extra",dict(b))
