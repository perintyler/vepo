from pathlib import Path
import hashlib
src=(Path(__file__).parent.parent/'edges83/trial.py').read_bytes()
assert hashlib.sha256(src).hexdigest()=='e46137b3ddbe8dd42b0f91cd9b7a4151197fd0b3d9ceeb43f09f98415cccf529'
exec(src.decode().split('def check(')[0])
total=[0]*8
def invoke(rows,fan):
    a=rows[0]
    s,r=a
    req=line(len(s),len(fan))+framed(a,True).split(b'\n',1)[1]
    for i in fan:
        b=rows[i]
        e=edits(a,b,key(a)==key(b))
        req+=line(len(b[0]),len(e))+b[0]+b''.join(line(*x) for x in e)
    lines=subprocess.check_output([sys.argv[1]],input=req).decode().splitlines()
    assert len(lines)==1+len(fan)
    u,proj=lines[0].split('\t')
    meta=list(map(int,u.split()))
    out={0:(meta[4],proj)}
    for i,o in zip(fan,lines[1:]):
        ns,p=o.split('\t')
        out[i]=(int(ns),p)
    total[0]+=len(out)
    total[1]+=sum(x for x,p in out.values())
    return meta,out
def check(group,rows):
    assert all(key(x) for x in rows)
    direct=[l.split('\t')[-1] for l in collect(sys.argv[2],rows,False)]
    total[0]+=len(rows)
    allmeta=[]
    for i,r in enumerate(rows):
        m,out=invoke([r],[])
        assert out[0][1]==direct[i]
        allmeta.append(m)
    for order,idx in enumerate((0,1)):
        indices=[idx]+[i for i in range(len(rows)) if i!=idx]
        a=[rows[i] for i in indices]
        ref=[direct[i] for i in indices]
        m=allmeta[idx]
        v,pre,post,depth,vis,tail,dec=m
        assert tail>=0
        allow=not v and not post and depth>=0 and tail==span(a[0])
        fan=list(range(1,len(a)))
        pay=[i for i in fan if not allow or key(a[0])!=key(a[i])]
        ms,star=invoke(a,fan)
        mh,hybrid=invoke(a,pay)
        assert m==ms==mh
        for i in range(len(a)):
            if star[i][1]!=ref[i]:print('mismatch',group,idx,i,star[i],ref[i],a[0],a[i])
            assert star[i][1]==ref[i]
            if i in hybrid:
                assert star[i]==hybrid[i]
            else:
                b=allmeta[indices[i]]
                assert ref[i]=='clean' and b[:4]==m[:4] and b[6]==dec
                assert b[4]-span(a[i])==vis-span(a[0]) and b[5]==span(a[i])
        cost=lambda out:sum(x for x,p in out.values())
        assert cost(star)>=cost(hybrid)
        saved=len(star)-len(hybrid)
        print(group,idx,m,'skipped',saved,'star',cost(star),'hybrid',cost(hybrid),'fresh',sum(t[4] for t in allmeta))
        for j,t in enumerate([saved,cost(star),cost(hybrid),sum(t[4] for t in allmeta),saved if pre else 0,len(a)]):total[j+2]+=t
prefix='package p\n'
for n in (1,2,4,16,32,64):
    fixed=''.join('var a%d int\n'%i for i in range(n))
    forms.extend([fixed+'var @ int\n','var @ int\n'+fixed])
forms.extend(['type t struct { for var : , {  @  ] y { := ) }\n\n','var @ int\n#','var @ int\n'])
for g,f in enumerate(forms):
    words=['q'+chr(i+65)*(n-1) for i,n in enumerate((2,63,4,7,8,9,15,31,32,62))]
    if g==len(forms)-1:words=['fazz','forx','fA','f'+'b'*62,'food','foo','for','fizz','f9','fall']
    check(g,[make(prefix+f.replace('#','// first\n// next\n' if i in (3,8) else ''),[w]*f.count('@')) for i,w in enumerate(words)])
print('paid calls and counted steps then requests skipped star hybrid fresh new and schedule size',total)
assert total[0]<=4500 and total[1]<=3000000
