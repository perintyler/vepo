from pathlib import Path
import sys,subprocess,hashlib
here=Path(__file__).resolve().parent
target=Path(sys.argv[2])
text=(here.parent/'shadow57/test.py').read_text()
exec(text[text.index("p='package"):text.index('assert len(sample)')])
plain=(target/'direct.txt').read_text().splitlines()
shadow=(target/'shadow.txt').read_text().splitlines()[1:]
assert len(direct)==len(plain)==495 and len(shadow)==54
feed=b''
rows=[]
for i,(tag,k,default,choices,j) in enumerate(meta):
    x={v:direct[j+n].split(b'\n',1)[1] for n,v in enumerate(choices)}
    expected={v:plain[j+n].split('\t')[2] for n,v in enumerate(choices)}
    order=[default^(y^(y>>1)) for y in range(len(x))] if k<=6 else [default]+[v for v in choices if v!=default]
    assert set(order)==set(x) and order[0]==default
    if k<=6:assert all((u^v).bit_count()==1 for u,v in zip(order,order[1:]))
    for mode in range(3):
        feed+=f'{mode} {len(order)} {len(x[default])}\n'.encode()+b''.join(x[v] for v in order)
    rows.append((tag,order,expected,shadow[3*i]))
print('plain stream',len(feed),hashlib.sha256(feed).hexdigest())
out=subprocess.run([sys.argv[1]],input=feed,stdout=subprocess.PIPE,check=True).stdout
(target/'work.txt').write_bytes(out)
sizes,*logs=out.decode().splitlines()
print(sizes,'calls',len(logs))
assert len(logs)==3*len(direct)
logs=iter(logs)
totals=[0]*4
hits=[0]*4
for tag,order,expected,s in rows:
    flags,n,*_=map(int,s.split('\t')[0].split())
    assert s.split('\t')[1]==expected[order[0]]
    costs=[]
    for mode in range(3):
        agg=[0]*5
        for j,v in enumerate(order):
            raw,issue=next(logs).split('\t')
            metrics=list(map(int,raw.split()))
            if not j:assert metrics[0]==n
            if not mode:assert issue==expected[v]
            if mode==2 and j and tag!='wide':assert metrics[-1]==1
            agg=[a+b for a,b in zip(agg,metrics+[int(issue!=expected[v])],strict=True)]
        costs.append(agg)
    # Refusing the certificate still yields the exact base. Pay every remaining full parse.
    guarded=costs[0][0] if flags else n
    print(tag,len(order),flags,guarded,*costs)
    for i,z in enumerate([guarded]+[c[0] for c in costs]):
        totals[i]+=z
        if not flags:hits[i]+=z
print('sums',totals,'admitted',hits)

