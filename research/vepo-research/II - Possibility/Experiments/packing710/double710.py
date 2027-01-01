from bound710 import *
if __name__=='__main__':
    args,opts,rows,G=input_data()
    missing=[(i,j) for i,j in combinations(sorted(G),2) if j not in G[i]]
    w=Work()
    for k in range(0,len(missing),512):
        batch=missing[k:k+512]
        bad=refuted(rows,batch,w)
        for (i,j),conflict in zip(batch,bad):
            if conflict:G[i].add(j);G[j].add(i)
    print("double",len(missing),sum(map(len,G.values()))//2,dict(w))
    s=optimize(G,w)
    print("independent",len(s),sorted(s),dict(w))
    assert all(G[i].isdisjoint(s) for i in s)
    print("check",verify(opts,rows,G,w),dict(w))
    result=greedy(args,opts,rows,G,list(sorted(s))+list(sorted(set(G)-s)))
    if result:
        x,sel=result
        print('cert',json.dumps([sorted(i for i in x if x[i]),sel]))
        data=(x,*args[1:],sel)
        c=test(*data)
        n=exact(*data)
        assert n is None or n>=1<<len(c)
