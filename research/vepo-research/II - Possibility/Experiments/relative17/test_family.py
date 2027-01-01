from model import *
from closure import Work,ranked
from random import Random
sys.path.append(str(root/'closure13'))
from analyze import consequences,quotient,residual,sat,bit,members
from network import count

def implicit(masks,n):
    return {(i,j) for i in range(n) for j in range(n) if i!=j and all(not (m>>i&1) or m>>j&1 for m in masks)}

def local_oracle():
    nonbinary=0
    for m in range(64):
        t={0,7}|{j+1 for j in range(6) if m>>j&1}
        links=implicit(t,3)
        approx={x for x in range(8) if all(not(x>>i&1) or x>>j&1 for i,j in links)}
        assert t<=approx
        assert (t==approx)==all((x&y) in t and (x|y) in t for x in t for y in t)
        if t==approx: continue
        nonbinary+=1
        x=min(approx-t)
        if x.bit_count()==1:
            assert {y for y in t if y&x}=={z for z in range(8) if z&x and z!=x}
        else:
            assert {y for y in t if not y&~x}=={z for z in range(8) if not z&~x and z!=x}
    print('nonbinary of 64',nonbinary)
    assert sat(((-1,2),(-1,-2,3)),0)
    for m in range(8): assert sat(((-1,2),(-1,-2,3)),m)==sat(((-1,2),(-1,3)),m)
    for n in range(2,10):
        for k in range(1,2**n-1):
            assert len(implicit({0,k,2**n-1},n))<n*(n-1)
    print('all single exceptions through 9')

def main():
    local_oracle()
    a,b,s,g,r,t,expand=instance(sys.argv[1])
    data=json.loads((here/'answers.json').read_bytes())
    labels={(p,m):v for p,m,v in data['labels']}
    eligible=set(data['eligible'])
    bad={k for k,v in labels.items() if not v and k[0] in eligible}
    extra=set()
    for p,vs in s.items():
        n=len(vs)
        masks={m for m in range(1<<n) if (p,m) not in bad}
        links=implicit(masks,n)
        for m in range(1<<n):
            assert (m in masks)==all(not (m>>i&1) or m>>j&1 for i,j in links)
        if links:
            print(p,vs,sorted(links))
            extra.update((-vs[i],vs[j]) for i,j in links)
    lexical=tuple(sorted(r))
    strict=tuple(sorted(r|{exclude(s,k) for k in bad}))
    graph=tuple(sorted(r|extra))
    n=len(g)
    assert all(len(c)==2 for c in graph)
    for f in (lexical,strict,graph):
        imp,work=consequences(f,n)
        assert not residual(f,imp)
        number,cost=count(imp)
        print('implications',len(f),sum(m.bit_count()-1 for m in imp.values()),'count',number,work,cost)
        assert number==data['records'][0]['lexical' if f==lexical else 'strict'][0]
    rng=Random(121917)
    changed=[]
    log=[]
    for i in range(35):
        weights=data['gains'][i] if i<3 else [rng.choice((-1,1)) for _ in range(n)]
        entries=[]
        for f in (lexical,strict,graph):
            w=Work()
            opt,=ranked(weights,f,work=w)
            c=Circuit()
            (size,z,neg),_=solve(f,weights,c)
            assert (z,-neg)==opt
            entries.append([*opt,w.subproblems,w.arc_visits,c.work['restriction_slots']])
        assert entries[1][:2]==entries[2][:2]
        if i<3:
            assert entries[2][:2]==[data['records'][i]['score'],data['records'][i]['mask']]
        if entries[0][:2]!=entries[2][:2]:
            changed.append(i)
            assert not sat(strict,entries[0][1])
        log.append([weights,entries])
    Path(sys.argv[2]).write_text(json.dumps(log,separators=(',',':'))+'\n')
    print('changed',changed,'score changes',sum(e[0][0]!=e[2][0] for w,e in log))
    print('totals by method',[[sum(e[j][k] for w,e in log) for k in (2,3,4)] for j in range(3)])
    if changed: print('first alteration',log[changed[0]][1])
    checked=0
    for start in range(0,n-7,8):
        for base in (0,(1<<n)-1):
            fixed=tuple((i if base else -i,) for i in range(1,n+1) if not start<i<=start+8)
            for f in (lexical,strict):
                opts=[]
                for m in range(256):
                    x=(base&~(255<<start))|(m<<start)
                    checked+=1
                    if sat(lexical,x) and (f==lexical or not selections(s,x)&bad):
                        opts.append((sum(g[j-1] for j in members(x)),-x))
                ans,_=solve(tuple(sorted(f+fixed)),g,Circuit())
                assert ans==(len(opts),*max(opts,default=(0,0)))
    print('slice masks',checked)
if __name__=='__main__':main()
