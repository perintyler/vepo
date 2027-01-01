from lazy302 import *
def generate(folder):
    D,path,B,L,C=build(folder,Work())
    data=(Path(__file__).parent.parent/'lazy302'/'steps.json').read_bytes()
    assert sha256(data).hexdigest()=='716892e13f21267aecbd12b995056f8ab4b51090b2128e09b50fc3fbfcc9a4fd'
    Q=json.loads(data)
    verify(path,C,Q,Work())
    assert sorted(i for row in Q for i in row)==sorted(path)
    paths=sorted(set().union(*D))
    batches=[sorted({path[i]for i in row})for row in Q]
    times=defaultdict(list)
    when={}
    for j,batch in enumerate(batches):
        for p in batch:times[p].append(j)
        for i in Q[j]:when[i]=len(times[path[i]])
    partial={}
    for i,T in times.items():
        if len(T)>1:
            partial[str(i)]=[[0 if not g else (1 if g>0 else -1)*when[abs(g)],len(b)]for g,b in B[i]]
    R=dict(refs=['6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b','d6036f206787580a4b0f6d8548b43e1579589ecf'],batches=batches,fragments=partial)
    return R,D
if __name__=='__main__':
    R,D=generate(sys.argv[1])
    data=(json.dumps(R,separators=(',',':'),sort_keys=True)+'\n').encode()
    print("route",len(data),sha256(data).hexdigest(),flush=True)
    (Path(sys.argv[2])/'route.json').write_bytes(data)
    from verify303 import check
    check(sys.argv[1],json.loads(data))
