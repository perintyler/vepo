from collections import Counter,defaultdict
import gzip,json,sys
from pathlib import Path
X=Path(__file__).parent
run=sys.argv[1]
with gzip.open(X/f'payload{run}.json.gz') as f:D=json.load(f)
P=[line.split()[2] for line in (X/f'test{run}.txt').read_text().splitlines()[1:97]]
assert len(set(P))==96
assert len(D)==76
L=[tuple((tr['active']>>(6*i))&63 for tr in D[:64]) for i in range(16)]
assert len(set(L))==16 and all(set(z)==set(range(64)) for z in L)
orders=[['left.go'],['right.go'],['left.go','right.go'],['right.go','left.go']]
heads=[108,109,119,119]
def frame(z):
    return json.dumps(z,separators=(',',':'),ensure_ascii=False).encode()
def verify(x,q,paths):
    pins=[P[i] for i in q]
    first=x['request_frame'].encode()
    assert first==frame(dict(paths=paths,deltas=pins))+b'\n'
    assert x['wire']==len(first)+len(x['response_frame'].encode())
    assert json.loads(x['response_frame'])=={k:x[k] for k in ('parses','report','pools_created')}
    r=x['report']['results']
    assert [v['delta_id'] for v in r]==pins
    body=sum(len(frame(v))+68 for v in r)
    hdr=heads[orders.index(paths)]
    extra=sum(len(str(x[k]))-1 for k in ('parses','pools_created'))
    assert hdr+extra+body==x['wire']
    return Counter(row=body,header=hdr,extra=extra,wire=x['wire'],out=len(first),parses=x['parses'],calls=1,positions=len(paths)*len(q))
stats=defaultdict(Counter)
diff=Counter()
allrows=list(range(96))
for t,tr in enumerate(D):
    block='intact' if t<64 else ('loss' if tr['missing'] else 'repair')
    for j,x in enumerate(tr['observed']):verify(x,allrows,orders[j])
    verify(tr['fresh'],allrows,orders[t%4])
    assert tr['fresh']['report']==tr['observed'][t%4]['report']
    for mode,z in tr['result'].items():
        v=stats[block,mode]
        assert z['reports']==[x['report'] for x in tr['observed']]
        seen=set()
        v.update(z['log'])
        for q in z['tape']:
            paths=q['path'] if isinstance(q['path'],list) else [q['path']]
            ids=q['idx'];seen.update(ids)
            v.update(verify(q['answer'],ids,paths))
            r=tr['observed'][orders.index(paths)]['report']['results']
            assert q['answer']['report']['results']==[r[i] for i in ids]
        assert seen==set(allrows)
    diff[block]+=tr['result']['xy']['wire']-tr['result']['xyb']['wire']
for k,v in stats.items():print(k,v)
print('saving',diff)
for k,s in [('xy',152554),('xyb',147514)]:
    assert stats['intact',k]['row']==16*s
assert diff['intact']>0

