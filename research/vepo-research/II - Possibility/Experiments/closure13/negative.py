from network import *
work=Counter()
assert guarded(((-1,2),),[1,-1],[1,2],work)==(0,0)
assert work['infeasible']==1
assert optimum((),[0]*12,work)==(0,0)
f=((-3,1),(-1,2,3))
g=[1,-1,-1]
wrong=optimum(f[:1],g,work)
right=guarded(f,g,[2],work)
assert wrong==(1,-1) and not sat(f,-wrong[1]) and right==(0,0)
assert certificates(f)==None
print('moved raw optimum',wrong,'true',right,'work',dict(work))
# Explicitly test the conditioned propagation claimed in the plan.
for name,f,g,opt in inputs():
    reach,_=from_edges(f,len(g))
    visits=0
    adj=defaultdict(list)
    for c in f:
        if len(c)==2: adj[-c[0]].append(c[1])
    for i in reach:
        z=bit(i)
        todo=[i]
        while todo:
            x=todo.pop()
            for y in adj[x]:
                visits+=1
                if not z&bit(y):
                    z|=bit(y)
                    todo.append(y)
        assert z==reach[i] and sat(f,z)
    print(name,len(g),visits,'all minimal conditioned masks legal')
