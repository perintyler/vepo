from helper571 import *
from fan558 import build
from donor_response import fingerprint
from attached_inverse import observe
from bisect import bisect_right
def manifest():
    path=Path(__file__).parent.parent/'variants569/main.log'
    assert sha256(path.read_bytes()).hexdigest()=='4d84510139f2859d2b601b37e31bd668468e686593c7bd30bdfed33fa63219db'
    return json.loads(path.read_text().split('json ')[1].splitlines()[0])

def columns(F,M,n,w):
    idx={(p,t):j for j,(p,t,*_) in enumerate(F)}
    assert len(idx)==len(F)
    buf={}
    for path,patterns,events in M:
        y=0
        for k,key in events:
            z=patterns[key]
            for t in bits(y^z):
                w.charge('events',1,400000)
                j=idx[path,t]
                if j not in buf:buf[j]=bytearray((n+7)//8)
                buf[j][k//8]|=1<<(k%8)
            y=z
    out=[0]*len(F)
    allm=(1<<n)-1
    for j,v in buf.items():
        a=int.from_bytes(v,'little')
        k=1
        while k<n:
            w.charge('prefix_words',2*((n+63)//64))
            a^=(a<<k)&allm
            k*=2
        out[j]=a
    return out

def requests(p,R,info,w):
    F=p.chunks
    names=defaultdict(set)
    paths=modules(p.old)|modules(p.new)
    inv={v:k for k,v in paths.items()}
    calls=set()
    for j,records in enumerate(info):
        src=F[j][0]
        for kind,path,n in records:
            if kind=='D':
                names[src,path[0],n].add(j)
                w['functions']+=1
                continue
            w['calls']+=1
            dest=(src,path[0]) if len(path)==1 else endpoint(path,inv[src],paths)
            if dest:calls.add((j,*dest,n,len(path)==1))
    w['resolved']=len(calls)
    for j,q,name,n,bare in sorted(calls):
        J=names[q,name,n]
        if not J:continue
        if not all(not r.target[j] or any(r.target[h] for h in J) for r in R):continue
        w['bare' if bare else 'explicit']+=1
        other={h for (u,k,a),H in names.items() if u==q and k==name and a!=n for h in H}
        yield j,q,name,n,bare,sorted(J),sorted(other)

def assess(p,R,info,M,L,w):
    out=columns(p.chunks,M,len(L),w)
    full=(1<<len(L))-1
    bad=other=explicit=0
    alarms=[]
    rules=list(requests(p,R,info,w))
    for j,q,name,n,bare,J,K in rules:
        m=out[j]
        for k in J:m&=~out[k]
        w.charge('test_words',(2*len(J)+len(K)+4)*((len(L)+63)//64))
        if not m:continue
        o=0
        for k in K:o|=out[k]
        a=m&o
        if not bare:explicit|=m
        bad|=m
        other|=a
        alarms.append((j,q,name,n,bare,J,K,m.bit_count(),a.bit_count()))
    print('stats',len(rules),len(alarms),bad.bit_count(),other.bit_count(),explicit.bit_count(),dict(w))
    print('alarms',Counter((a[4],a[7]==len(L),bool(a[8])) for a in alarms))
    for row in sorted(alarms,key=lambda a:(a[4],-a[8],-a[7]))[:10]:
        print('alarm',p.chunks[row[0]][:2],row)
    return out,rules,alarms
def main():
    p,R=build()
    S=dict(zip(p.a.atlas.paths,p.a.atlas.streams))
    M,L=manifest()
    w=Work()
    inputs=[S[path][t][1] for path,t,*_ in p.chunks]
    info=read_inventory(inputs,w)
    out,rules,alarms=assess(p,R,info,M,L,w)
    i=0
    image={path:b''.join(S[path][t][1] for t in bits(patterns[events[0][1]])) for path,patterns,events in M}
    assert fingerprint(image)=='ef754fcc023b103508641f963ad2a79016cbe2c1eb93daa9f83c6cba859cd489'
    for tag,state,lit in [('old',p.old,R[0].target),('new',p.new,R[1].target),('chosen',image,[a&1 for a in out])]:
        files=observe(p.a.atlas.paths,state,Work()) if tag!='chosen' else state
        w.charge('images',sum(map(len,files.values())))
        records=read_inventory(list(files.values()),w)
        actual=Counter((path,r) for path,items in zip(files,records) for r in items)
        pred=Counter((p.chunks[j][0],r) for j,items in enumerate(info) if lit[j] for r in items)
        print('reparse',tag,sum(actual.values()),sum((pred-actual).values()),sum((actual-pred).values()))
        if tag=='chosen':
            wrong=0
            for j,q,name,n,bare,J,K,count,other in alarms:
                if lit[j] and not any(lit[k] for k in J):
                    ok=not actual[q,('D',(name,),n)]
                    wrong+=not ok
            print('wrong',wrong)
    print('work',dict(w))
    print('json',json.dumps([info,rules,alarms]))
if __name__=='__main__':main()
