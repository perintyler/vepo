from source import lines,scan,fetch
from pathlib import Path
from collections import defaultdict,Counter
from tempfile import TemporaryDirectory
from hashlib import sha256
from trace_model import build_reader
import sys,json,os,subprocess
def run(folder,route):
    ix=json.loads((Path(__file__).parent.parent/'obligations11'/'sources.json').read_bytes())
    old,new=[fetch(ix,folder,route[key])for key in ['old','new']]
    P=route['paths']
    assert P==sorted(old.keys()|new.keys())
    A=[[d.get(p,b'')for p in P]for d in (old,new)]
    current=A[0].copy()
    allsites={}
    paid=Counter()
    bytes0=0
    checks=0
    def inspect(state):
        nonlocal bytes0,checks
        decl=defaultdict(list)
        used=set()
        for i,buf in enumerate(state):
            if (i,buf)not in allsites:
                bytes0+=len(buf)
                assert bytes0<40000000
                allsites[i,buf]=[(n,h,r)for r in lines(buf)for n,h in scan(r)]
            checks+=len(allsites[i,buf])
            assert checks<40000000
            for n,h,r in allsites[i,buf]:
                if h:decl[n].append((i,r))
                else:used.add((n,i,r))
        return decl,used
    X=[inspect(s)for s in A]
    keep={n for n in X[0][0].keys()|X[1][0].keys()if all(len(d[n])<=1 for d,u in X)}
    uses={}
    for k in X[0][1]|X[1][1]:
        n=k[0]
        if n in keep and all(d[n]for d,u in X if k in u):
            uses[k]={s for d,u in X if k in u for s in d[n]}
    print("rules",len(keep),len(uses))
    assert len(uses)==9665
    samples=[]
    for t,row in enumerate(route['batches']):
        assert 1<=len(set(row))==len(row)<=8
        for i in row:
            p=P[i]
            if not paid[i]and p in route['partial']:
                pieces=[]
                for s,a,b in route['partial'][p]:
                    buf=A[s][i]
                    assert 0<=a<b<=len(buf)and (not a or buf[a-1]==10)and (b==len(buf)or buf[b-1]==10)
                    pieces.append(buf[a:b])
                value=b''.join(pieces)
                assert value!=A[1][i]
                samples.append((i,A[0][i],value,A[1][i]))
            else:value=A[1][i]
            assert current[i]!=value
            current[i]=value
            paid[i]+=1
        d,u=inspect(current)
        assert all(len(d[n])<=1 for n in keep)
        assert u<=X[0][1]|X[1][1]
        assert all(len(d[k[0]])==1 and d[k[0]][0]in uses[k]for k in u&uses.keys())
        print("batch",t+1,len(row),len(u&uses.keys()),sha256(b''.join(sha256(data).digest()for data in current)).hexdigest())
    assert current==A[1]
    assert len(paid)==151 and sum(paid.values())==163
    assert {P[i]for i,v in paid.items()if v==2}==set(route['partial']) and len(samples)==12
    print("checked",len(allsites),bytes0,checks)
    with TemporaryDirectory(dir=os.environ.get("TMPDIR"))as tmp:
        cc=build_reader(Path(tmp))
        args=[]
        for i,x,y,z in samples:
            for b in (x,y,z):
                p=Path(tmp)/str(len(args))
                p.write_bytes(b)
                args.append(p)
        proc=subprocess.run([cc,*args],text=True,capture_output=True,check=True)
        print("parser",proc.stderr.strip())
        flags=[int(line.split()[-1])for line in proc.stdout.splitlines()if line.startswith("P ")]
        for k,(i,*_)in enumerate(samples):print("flags",i,flags[3*k:3*k+3],P[i])
if __name__=='__main__':run(sys.argv[1],json.loads(Path(sys.argv[2]).read_bytes()))
