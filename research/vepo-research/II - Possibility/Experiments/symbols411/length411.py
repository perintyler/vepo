from leaf402 import *
from watch_tree import Budget, build, walk, lower, check_tree
from probe405 import learn
from random import Random

CALL=re.compile(rb'\b([a-zA-Z_]\w*)[ \t]*\(')
def acquire(root):
    a,b=collect(root)
    ix=json.loads((Path(__file__).parent.parent/"obligations11/sources.json").read_bytes())
    out=[]
    for ref,m in zip(REFS,(a,b)):
        d=defaultdict(set)
        for path,s in m:
            if re.fullmatch(rb"[a-zA-Z_]\w*",s.encode()):
                d[len(s)].add(s.encode())
        c=defaultdict(Counter)
        for data in fetch(ix,root,ref).values():
            for match in CALL.finditer(data):
                s=match[1]
                c[len(s)][s]+=1
        print(ref,"keys",sum(map(len,d.values())),"tokens",sum(map(len,c.values())),sum(sum(q.values()) for q in c.values()))
        out.append((d,c))
    x,y=[pair[0] for pair in out]
    widths={k:len(x[k]^y[k]) for k in sorted(x.keys()|y.keys())}
    print("switches",sum(widths.values()),"width",max(widths.values()),"rows",sum(1<<w for w in widths.values()),"hist",sorted(Counter(widths.values()).items()))
    return out

def evaluate(t,d,c):
    z=0
    for s,w in c.items():
        v,h=walk(t,s)
        assert h==(s in d)
        z+=v*w
    return z
def compute(d,c,work):
    front,back,g,two=[learn(d,c,m,work[m]) for m in ("front","back",1,2)]
    look=build(d,c,work["grow"])
    low=lower(d,c,work["lower"])
    v=[evaluate(t,d,c) for t in (front,back,g,two,look)]
    best=min(v)
    assert low<=best
    return [sum(c[s]*len(s) for s in d),sum(w for s,w in c.items() if s not in d),*v,low,best]
def budgets():
    return {k:Budget() for k in ("front","back",1,2,"grow","lower")}
def sweep(d,c):
    work=budgets()
    rows=[]
    for k in sorted(d):
        if not d[k]:continue
        if k>64:
            if set(c[k])-d[k]:
                print("abstain",k,len(d[k]),len(c[k]))
                continue
            z=sum(c[k].values())*k
            rows.append([z,0]+[z]*7)
            continue
        v=compute(tuple(sorted(d[k])),c[k],work)
        if v[4]>v[-1] or v[-1]>v[-2]:
            print("nontrivial",k,len(d[k]),len(c[k]),v)
        rows.append(v)
    print("tested",len(rows),"tight",sum(v[-1]==v[-2] for v in rows),"strict",sum(v[4]>v[-1] for v in rows))
    print("total",list(map(sum,zip(*rows))))
    print("work",{str(k):dict(v) for k,v in work.items()})
if __name__=="__main__":
    for d,c in acquire(sys.argv[1]):
        sweep(d,c)
