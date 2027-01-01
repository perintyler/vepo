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
stats=defaultdict(Counter)
seen=Counter()
for t,z in enumerate(d['history']):
    obs=z['observes']
    assert z['result']['remember']==z['result']['retry']
    assert z['fresh']['report']==obs[t%4]['report']
    for m,r in z['result'].items():
        assert r['reports']==[o['report'] for o in obs]
        v=stats[m]
        for ids,j,a in r['tape']:
            assert a['report']['results']==[obs[j]['report']['results'][i] for i in ids]
            v.update(wire=a['tx']+a['rx'],calls=1,parses=a['parses'],positions=len(ids)*(1+(j>1)))
        if m not in d['guards']:continue
        assert r['tape'][0][0:2]==[list(range(65)),0]
        assigned=set()
        for i,j in r['events']:
            if j=='recipe':
                assert t==8 and i==1
                continue
            if j=='refuse':
                assert any(g['i']==i and not g['ok'] for g in d['guards'][m])
                v.update(refused=1)
                continue
            assert i<64 and i not in assigned
            assigned.add(i)
            assert not set(z['loss'])&{d['blob'],d['tree'],d['bases'][i]}
            o=obs[0]['report']['results'][i]
            assert o['delta_id']==pins[i] and 'files' in o
            q=obs[1]['report']['results'][i]
            f,=q['files']
            assert q['delta_id']==pins[i] and f['digest']==d['dgs'][i] and not f['executable']
            assert f['issue']==obs[1]['report']['results'][j]['files'][0]['issue'] if t==0 else True
            g,=[g for g in d['guards'][m] if g['i']==j]
            assert f['issue']==g['issue']
            v.update(derived=1)
            if m=='remember':seen['error' if f['issue'] else 'clean']+=1
        assert set(r['tape'][1][0])==set(range(65))-assigned
        assert r['tape'][1][1]==1
print('registration',sum(len(k.encode()) for r in d['saved'] for k in r))
for m,v in stats.items():
    v.update(monitored=len(d['guards'].get(m,[])))
    print(m,v)
print('derived',seen,'destinations',len(d['history'])*65*4)

for m,v in d['guards'].items():
    print('blocked',m,Counter(k['i'] for k in v if not k['ok']))
print('prior move',d['move']['old_delta_id'])

