import json,gzip,sys,hashlib
from collections import Counter,defaultdict
from pathlib import Path
X=Path(__file__).parent
with gzip.open(X/('payload'+sys.argv[1]+'.json.gz')) as f:d=json.load(f)
pins=d['pins'];assert len(set(pins))==65
def git(typ,b):return hashlib.sha1(typ+b' '+str(len(b)).encode()+b'\0'+b).hexdigest()
assert git(b'blob',d['source'].encode())==d['blob']
base=b'100644 base.go\0'+bytes.fromhex(d['blob'])
assert git(b'tree',base)==d['small']
assert git(b'tree',base+b'100644 edit.go\0'+bytes.fromhex(d['blob']))==d['tree']
for i,(pin,origin,ops,conflicts) in enumerate(d['saved']):
    assert pin==pins[i] and json.loads(origin)['git_oid']==d['bases'][i] and json.loads(conflicts)==[]
    v,=json.loads(ops)
    assert v['path']=='edit.go'
    op=v['op']
    if i==64:
        assert op==dict(kind='put_blob',blob=d['opaque'],executable=False)
    else:
        assert op['kind']=='replace_anchor' and op['anchor_before']+op['target']+op['anchor_after']==d['source']
        assert op['anchor_before']+op['replacement']+op['anchor_after']==d['entries'][i]
move=d['move']
assert move['new_delta_id']!=pins[0]==move['old_delta_id']
import random
with gzip.open(X.parent/'split206'/'raw1.json.gz') as f:reference=json.load(f)
assert d['entries'][:64]==reference['samples'][:64]
def parse(row):
    out=[]
    for word in row.split('\t')[0].split():
        if word[0].isdigit():
            q,p,t,m,r,z,y,e=map(int,word.split(','))
            out.append((q,p,t,m,r,86 if q<165 and 86<=z<=89 else z,y,e))
    return out
F=list(map(parse,reference['forced'][:64]))
rows=[[j for j in range(64) if F[i]==F[j]] for i in range(64)]
assert all(len(r)==16 for r in rows)
bad=set()
import subprocess
exe=Path(sys.argv[2])/'probe'
assert hashlib.sha256(exe.read_bytes()).hexdigest()=='5a1aaf7ca9994d7177a425c031d0c6394f9c28d7d7fe1859f19ac230298462a6'
cold={}
def visible(t,j):
    loss=d['history'][t]['loss']
    return not set(loss)&{d['blob'],d['tree'],d['bases'][j]} and (t,j)!=(9,1)
def predict(m):
    log=d['guards'].get(m,[])
    counts=Counter()
    for g in log:
        i=g['i']
        assert visible(g['t'],i)
        counts[g['t'],g['r']]+=1
        if i not in cold:
            s=d['entries'][i].encode()
            cold[i]=subprocess.check_output([exe,'force'],input=f'{len(s)} 1\n'.encode()+s).decode()
        assert g['row']==cold[i]==reference['forced'][i]+'\n'
    print('lanes',m,counts)
    if m in d['created'] or m=='pivot':
        rng=random.Random(206)
        seen=[]
        for name,t,r,G,P,nxt in d['plans']:
            if name!=m:continue
            assert [rng.choice(g) for g in G]==P
            seen.extend((t,r,i) for i in P)
            new=[]
            for g,i in zip(G,P,strict=True):
                classes=defaultdict(list)
                for j in g:
                    assert visible(t,j)
                    if j in rows[i]:continue
                    k=next((k,b) for k,(a,b) in enumerate(zip(F[i],F[j])) if a!=b)
                    classes[k].append(j)
                new.extend(classes.values())
            assert new==nxt
        assert seen==[(g['t'],g['r'],g['i']) for g in log]
    if m in d['created']:
        got={}
        Z=Counter()
        for t,i,j,dormant in d['created'][m]:
            assert i not in got and i in rows[j] and dormant==(not visible(t,i))
            assert any(g['i']==j and g['t']<=t for g in log)
            got[i]=t,j
            Z[t,dormant]+=1
        assert set(got)==set(range(64))
        first={}
        for t,z in enumerate(d['history']):
            for i,j in z['result'][m]['events']:
                if type(j)!=int:continue
                assert got[i][0]<=t and got[i][1]==j and visible(t,i)
                first.setdefault(i,t)
        assert set(first)==set(got)
        print('created',m,Z,'first',Counter(first.values()))
    if m in d['certs']:
        def keys(i):
            s=d['entries'][i].encode()+b'\0'
            for w in reference['forced'][i].split('\t')[0].split():
                if not w[0].isdigit():continue
                q,p,t0,mark,r,z,y,e=map(int,w.split(','))
                yield (q,s[p:r+1]),p,(t0-p,mark-p if mark>=0 else -1,r-p,z,y,e)
        Z=Counter();seen=set();source={}
        for t,i,j,dormant,n in d['certs'][m]:
            assert i not in seen and i in rows[j] and dormant==(not visible(t,i))
            assert any(g['i']==j for g in log[:n])
            assert log[n-1]['t']<=t
            support={(key,u,v) for g in log[:n] for key,u,v in keys(g['i'])}
            anywhere={(key,v) for key,u,v in support}
            for key,u,v in keys(i):
                assert (key,v) in anywhere
                if (key,u,v) not in support:
                    assert m!='offset'
                    Z['must_shift']+=1
                Z['required']+=1
            seen.add(i)
            source[i]=t,j
            Z['dormant' if dormant else 'visible']+=1
        assert seen==set(range(64))
        for t,h in enumerate(d['history']):
            for i,j in h['result'][m]['events']:
                if type(j)==int:
                    assert source[i][0]<=t and source[i][1]==j and visible(t,i)
        print('leaf audit',m,Z)
    return len(log),64-len(set().union(*(set(rows[g['i']]) for g in log)))
stats=defaultdict(Counter)
cache=defaultdict(dict)
for t,z in enumerate(d['history']):
    obs=z['observes']
    assert [v['report'] for v in z['fresh']]==[v['report'] for v in obs]
    for m,r in z['result'].items():
        assert r['reports']==[v['report'] for v in obs]
        v=stats[m]
        for ids,j,a in r['tape']:
            assert a['report']['results']==[obs[j]['report']['results'][i] for i in ids]
            v.update(wire=a['tx']+a['rx'],calls=1,parses=a['parses'],positions=len(ids))
        if m=='edited':continue
        assert r['tape'][0][0:2]==[list(range(65)),0]
        assigned=set()
        native=set(r['tape'][1][0])
        assert r['tape'][1][1]==1
        for i,j in r['events']:
            assert i<64 and not set(z['loss'])&{d['blob'],d['tree'],d['bases'][i]}
            o=obs[0]['report']['results'][i]
            assert o['delta_id']==pins[i] and 'files' in o
            q=obs[1]['report']['results'][i]
            f,=q['files']
            assert q['delta_id']==pins[i] and f['digest']==d['dgs'][i] and not f['executable']
            if (t,i)==(9,1):assert j=='recipe' and i in native;continue
            if j=='store':
                assert i in native and i not in cache[m]
                cache[m][i]=q
                v.update(stored=1)
                continue
            if j=='refuse':
                assert i in bad and i in native
                v.update(refused=1)
                continue
            assert i not in assigned and i not in native
            assigned.add(i)
            if j=='native-hit':
                assert cache[m][i]==q
                v.update(replayed=1)
                continue
            assert i in rows[j]
            g,=[g for g in d['guards'][m] if g['i']==j]
            assert g['ok'] and f['issue']==g['issue']
            v.update(derived=1,error=int(bool(f['issue'])))
        assert assigned==set(range(65))-native
for m,v in stats.items():
    a=len(d['guards'].get(m,[]))
    b=v['stored']
    if m!='edited':
        assert (a,b)==predict(m)
        for g in d['guards'].get(m,[]):assert g['ok']
        print('eligible',m,a,b,a+b)
    print(m,v,'probes',a,'full parses',v['parses']+a)
print('registration',sum(len(k.encode()) for r in d['saved'] for k in r))
print('single packet oracles',len(cold))
