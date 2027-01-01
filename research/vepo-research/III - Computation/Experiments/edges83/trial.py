from pathlib import Path
import hashlib
base=(Path(__file__).parent.parent/'rename82/trial.py').read_bytes()
assert hashlib.sha256(base).hexdigest()=='820852987cb2f2985a9ce6184b230fc8b6547983dfa9adfd3b7ac3c7a24864d6'
exec(base.decode().split('rows=[]')[0])
def edits(a,b,split):
    s,r=a
    t,w=b
    assert key(a)==key(b) or not split
    pairs=zip(r,w) if split else [((0,len(s)),(0,len(t)))]
    out=[]
    for (l,u),(x,y) in pairs:
        while l<u and x<y and s[l]==t[x]:l+=1;x+=1
        while l<u and x<y and s[u-1]==t[y-1]:u-=1;y-=1
        if l!=u or x!=y:out.append((l,u,l+y-x,x))
    z=s
    for l,u,v,x in out[::-1]:
        assert z[:u]==s[:u]
        z=z[:l]+t[x:x+v-l]+z[u:]
    assert z==t and out
    return out[::-1]
def line(*a):return (' '.join(map(str,a))+'\n').encode()
def span(row):return sum(j-i-1 for i,j in row[1])
def check(group,rows):
    nr=len(rows)
    assert 10<=nr<=14 and len(set(s for s,r in rows))==nr
    idx=range(nr)
    masks=[list(map(int,l.split())) for l in collect(sys.argv[2],rows,True)]
    direct=[l.split('\t')[-1] for l in collect(sys.argv[3],rows,False)]
    edges=[]
    packets=[]
    for i in idx:
        fan=[]
        edges.append((i,i,0,0,0))
        s,r=rows[i]
        for j in idx:
            if i==j:continue
            t,w=rows[j]
            for mode in (1,2):
                ee=edits(rows[i],rows[j],mode==2 and key(rows[i])==key(rows[j]))
                edges.append((i,j,mode,len(ee),sum(v-l for l,u,v,x in ee)))
                fan.append(line(len(t),len(ee))+t+b''.join(line(*e) for e in ee))
        packets.append(line(len(s),len(fan))+s+b''.join(fan))
    buf=b''.join(packets)
    output=subprocess.check_output([sys.argv[1]],input=buf).decode().splitlines()
    assert len(output)==len(edges)
    records=[]
    diffs=[]
    for (i,j,mode,ne,nb),o in zip(edges,output):
        counts,projection=o.split('\t')
        ns,nm,nruse=map(int,counts.split())
        if mode==0:assert ns==masks[i][3] and projection==direct[i]
        if projection!=direct[j]:diffs.append((i,j,mode,direct[j],projection))
        records.append((ns,ne,nb,nm,nruse,i,j,mode,projection==direct[j]))
    counters[0]+=len(edges)+2*len(rows)
    counters[1]+=sum(t[0] for t in records)+sum(m[3] for m in masks)
    counters[2]+=sum(t[3] for t in records)
    print('group',group,'bytes',sum(len(s) for s,r in rows),'tails',sum(map(span,rows)),'framing',hashlib.sha256(buf).hexdigest())
    print('calls',len(edges),'diffs',len(diffs),diffs[:1],'edge hash',hashlib.sha256(repr(records).encode()).hexdigest())
    assert all(direct[i]=='clean' for i,m in enumerate(masks) if not m[0])
    def report(name,selected):
        print(name,len(selected),*(sum(t[h] for t in selected) for h in range(5)))
    fresh={t[6]:t for t in records if not t[7]}
    report('fresh',fresh.values())
    report('sequential',[min(t for t in records if t[6]==j and t[8] and t[5] in (j,j-1)) for j in idx])
    relaxed=[min(t for t in records if t[6]==j and t[8]) for j in idx]
    report('optimistic',relaxed)
    print('parents',[(t[5],t[7]) for t in relaxed])
    for name,order in [('short',sorted(idx,key=lambda i:span(rows[i]))),('long',sorted(idx,key=lambda i:-span(rows[i])))]:
        groups={}
        paid=[]
        tested=0
        for i in order:
            k=key(rows[i])
            assert k
            j=groups.setdefault(k,i)
            if i==j or masks[j][0]:
                paid.append(fresh[i])
                continue
            assert direct[i]=='clean' and not masks[i][0]
            if masks[j][4]==span(rows[j]):
                assert fresh[i][0]==fresh[j][0]-span(rows[j])+span(rows[i])
                tested+=1
        report(name,paid)
        print('affine',tested,'fail',sum(m[0]!=0 for m in masks),'delta',sum(t[0] for t in relaxed)-sum(t[0] for t in paid))
    print('residuals',[(m[0],m[4]-span(r),m[3]-span(r)) for r,m in zip(rows,masks)])
counters=[0,0,0]
prefix='package p\n'
forms+=[''.join('var a%d int\n'%j for j in range(64))+'var @ int\n','var @ = #\n','type t struct { for var : , {  @  ] y { := ) }\n\n']
for g,f in enumerate(forms):
    a=[]
    for i,n in enumerate([2,63,7,7,10,10,11,12,13,14,15,16]):
        ws=['q'+chr(65+i)*(n-1) for j in range(f.count('@'))]
        a.append(make(prefix+f.replace('#',str(i)),ws))
    check(g,a)
check(10,[make('package @\n',[w]) for w in ['fazz','forx','fA','f'+'b'*62,'food','foo','for','fizz','f9','fall','fabc','f0']])
check(11,[make('package @\n',['a'+'b'*n]) for n in [1,2,3,4,5,6,7,8,9,10,11,62]])
print('calls countedSteps edgeLogs',*counters)
assert counters[0]<=5000 and counters[1]<3000000
