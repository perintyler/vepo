from layer310 import *
D,path,B,C,F,cores=load310(sys.argv[1])
w=dict(p=list(path.values()),b=[[(g,len(b))for g,b in B[i]]for i in range(len(B))],c=C,o=[list(labels(m))for m in cores])
assert list(path)==list(range(1,len(path)+1))
data=json.dumps(w,sort_keys=True,separators=(',',':')).encode()
print(len(data),sha256(data).hexdigest())
(Path(sys.argv[2])/'data.json').write_bytes(data)
