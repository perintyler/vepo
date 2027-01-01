from route311 import *
def verify311(D,plan,good=True):
    f=Index308(D,Work())
    X=[]
    print("check",replay(*D,plan,Work(),X.append))
    hist=[len(f.observe(Y))for Y in X]
    costs=[sum(len(b)for p,b in y.items()if b!=x[p])for x,y in zip(X,X[1:])]
    print("violations",hist,"bytes",sum(costs),max(costs))
    assert (not any(hist))==good
    return X
if __name__=='__main__':
    dest=Path(sys.argv[2])
    D,path,B,C,F,cores=load310(sys.argv[1])
    verify311(D,json.loads(Path('research/possibility/visits.json').read_bytes()),False)
    w=Work()
    V=options310(path,C,F,cores,w)
    for j,u in enumerate(V):
        assert j<2
        limits=counts(path,u,131)
        Z,why=domain(path,C,limits,8,w)
        print("candidate",j,why,flush=True)
        if not Z:continue
        status,Q=solve302(path,C,limits,Z,8,w)
        if Q:
            best=compress(path,C,Q,w)
            assert Counter(p for row in best for p in set(path[i]for i in row))==limits
            R,_=generate(D,path,B,C,best)
            data=(json.dumps(R,sort_keys=True,separators=(',',':'))+'\n').encode()
            print("route",j,len(data),sha256(data).hexdigest(),flush=True)
            (dest/f'route{j}.json').write_bytes(data)
            (dest/f'steps{j}.json').write_text(json.dumps(best))
            verify311(D,json.loads(data))
            if len(best)==21:break
