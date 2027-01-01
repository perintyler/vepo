from integrity import cases143
from pathlib import Path
from hashlib import sha256
import json,os,sys,subprocess,tempfile,trace_model
E=Path(__file__).resolve().parent
def blobs(folders):
    raw={}
    for _,_,a,b in cases143(folders):
        for v in [*a.values(),*b.values()]:
            if v:assert raw.setdefault(sha256(v).hexdigest(),v)==v
    return raw
demo=b'fn demo(x:T,y:T) { x.y::<u8>(); outer::run(1); fn here() { f(); } }\n'
def run(raw):
    trace_model.HERE=E
    ordered=sorted(raw)
    assert len(ordered)<=1998
    data={}
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
        folder=Path(tmp)
        exe=trace_model.build_reader(folder)
        for start in range(0,len(raw),56):
            keys=ordered[start:start+56]
            opts=[]
            for i,v in enumerate([raw[k] for k in keys]+[demo,b'fn oops( {\n']):
                p=folder/str(i)
                p.write_bytes(v)
                opts.append(p)
            r=subprocess.run([exe,*opts],capture_output=True,check=True,text=True)
            print(start,len(keys),r.stderr.strip(),file=sys.stderr,flush=True)
            rows=[]
            for line in r.stdout.splitlines():
                kind,*vals=line.split()
                ns=list(map(int,vals))
                if kind=='P':
                    assert len(rows)==ns[0]
                    rows.append([ns[1],[],[]])
                else:
                    assert kind in ['F','C'] and len(ns)==(8 if kind=='F' else 7)
                    rows[-1][1 if kind=='F' else 2].append(ns)
            assert rows[-2][0]==0 and rows[-1][0]==1
            assert [v[3] for v in rows[-2][1]]==[2,0]
            assert [(v[3],v[-1]) for v in rows[-2][2]]==[(0,2),(1,1),(0,0)]
            for k,row in zip(keys,rows[:-2],strict=True):data[k]=row
    print(json.dumps(data,sort_keys=True))
if __name__=='__main__':run(blobs(sys.argv[1:]))
