from pathlib import Path
import sys, json, tempfile, os, subprocess, re
from collections import defaultdict, Counter
from source import fetch
from visit_route import REFS
import trace_model

def collect(root):
    ix=json.loads((Path(__file__).parent.parent/"obligations11/sources.json").read_bytes())
    ans=[]
    trace_model.HERE=Path(__file__).parent
    with tempfile.TemporaryDirectory(dir=os.environ["TMPDIR"]) as t:
        reader=trace_model.build_reader(Path(t))
        for ref in REFS:
            files=fetch(ix,root,ref)
            paths=list(files)
            args=[]
            for i,data in enumerate(files.values()):
                args.append(Path(t)/str(i))
                args[-1].write_bytes(data)
            size=sum(map(len,files.values()))
            assert size<=20_000_000
            r=subprocess.run([reader,*args],text=True,capture_output=True,check=True)
            d=defaultdict(list)
            errors=0
            for row in r.stdout.splitlines():
                tag,*fields=row.split()
                if tag=="P":
                    j,e=map(int,fields)
                    errors+=e
                    p=paths[j]
                    b=files[p]
                else:
                    i,k,a,c,h=map(int,fields)
                    assert tag=="F" and i<=a<c<=h<k<=len(b)
                    d[p,b[a:c].decode()].append((b[i:h],b[h:k]))
            print("input",ref,len(files),size,errors,r.stderr.strip(),len(d),sum(len(v)>1 for v in d.values()))
            assert len(d)<=25000
            ans.append({k:v[0] for k,v in d.items() if len(v)==1})
    return ans

def clean(h):
    return ' '.join(h.decode().split())

if __name__=="__main__":
    x,y=collect(sys.argv[1])
    both=sorted(k for k in x.keys()&y.keys() if x[k]!=y[k])
    same=[k for k in both if x[k][0]==y[k][0]]
    print("changed",len(both),"same header",len(same))
    for i,k in enumerate(same):
        print("P",i,k[0],clean(y[k][0]),*(len(z[k][1]) for z in (x,y)))
    for i,k in enumerate(sorted(y)):
        h,b=y[k]
        if re.search(rb'fn \w+\(\w+: &(?:str|\[u8\])\)\s*-> (?:bool|usize|String|Option<|&str)',h) and len(b)<2500:
            print("S",i,k[0],clean(h),len(b))
