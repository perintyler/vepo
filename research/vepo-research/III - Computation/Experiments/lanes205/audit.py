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
rows=json.loads((X.parent/'schedule201'/'matrix.txt').read_text().splitlines()[-1][7:])
assert len(rows)==64
classes={tuple(v) for v in rows if v}
bad={i for i,v in enumerate(rows) if not v}
import subprocess
exe=Path(sys.argv[2])/'probe'
assert hashlib.sha256(exe.read_bytes()).hexdigest()=='5a1aaf7ca9994d7177a425c031d0c6394f9c28d7d7fe1859f19ac230298462a6'
with gzip.open(X.parent/'schedule201'/'payload1.json.gz') as f:assert d['entries']==json.load(f)['entries']
perm=list(range(64))
random.Random(205).shuffle(perm)
assert d['perm']==perm
cold={}
def predict(m):
    log=d['guards'].get(m,[])
    order=d['marks'][m]
    if m=='bin':
        reps={}
        for i in perm:
            s=d['entries'][i]
            reps.setdefault((len(s),tuple(j for j,v in enumerate(s) if v=='\n')),i)
        assert order==list(reps.values())
    elif m!='memo':assert order==perm[:26]
    covered=set();idx=0;want=[];dups=0;lengths=[]
    for r,n in enumerate(d['widths'].get(m,[])):
        batch=[i for i in order[idx:idx+n] if i not in covered]
        idx+=n
        lengths.append(len(batch))
        for i in batch:
            g=log[len(want)]
            assert (i in covered)==('duplicate' in g)
            if i in covered:assert g['duplicate'] in rows[i]
            dups+=int(i in covered)
            want.append((0,r,i))
            covered.update(rows[i])
            if i not in cold:
                s=d['entries'][i].encode()
                cold[i]=subprocess.check_output([exe,'force'],input=f'{len(s)} 1\n'.encode()+s).decode()
            assert g['row']==cold[i]
    assert [(g['t'],g['r'],g['i']) for g in log]==want
    print('lanes',m,lengths,dups)
    return len(want),64-len(covered)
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
            if (t,i)==(8,1):assert j=='recipe' and i in native;continue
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
        for g in d['guards'].get(m,[]):assert g['i'] in d['marks'][m] and g['ok']==bool(rows[g['i']])
        print('eligible',m,a,b,a+b)
    print(m,v,'probes',a,'full parses',v['parses']+a)
print('registration',sum(len(k.encode()) for r in d['saved'] for k in r))
print('single packet oracles',len(cold))
