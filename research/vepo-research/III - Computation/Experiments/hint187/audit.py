from collections import Counter,defaultdict
import gzip,json,sys
from pathlib import Path
X=Path(__file__).parent
run=sys.argv[1]
with gzip.open(X/f'payload{run}.json.gz') as f:D=json.load(f)
P=[line.split()[2] for line in (X/f'test{run}.txt').read_text().splitlines()[1:49]]
assert len(set(P))==48
from codebook import panels,states,policies
assert len(D)==85
old=0
acq=Counter()
hintwork=Counter()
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
allrows=list(range(48))
for t,tr in enumerate(D):
    block=tr['block']
    assert (block,tr['active'],tr['missing'])==list(panels())[t]
    w,hint=policies(tr['active'],old)
    assert hint==tr['hint']
    old=tr['active']
    s=states(old)
    hintwork[block]+=hint[1]
    acq[block]+=tr['observed'][0]['wire']
    for j,x in enumerate(tr['observed']):verify(x,allrows,orders[j])
    verify(tr['fresh'],allrows,orders[t%4])
    assert tr['fresh']['report']==tr['observed'][t%4]['report']
    for mode,z in tr['result'].items():
        v=stats[block,mode]
        prev=v['row']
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
        if w[mode] and not tr['missing']:
            opt=sum((719,894,894,724)[x] for x in s)
            penalty=sum((143,187,187)[x] for x,y in zip(s,w[mode]) if x==y)
            if mode=='oracle' or block=='stable' and mode in ('coded','prior'):assert penalty==0
            if mode=='coded' and block=='enemy':assert all(x==y for x,y in zip(s,w[mode]))
            assert v['row']-prev==opt+penalty,(block,t,mode,v['row']-prev,opt,penalty)
            v.update(opt=opt,penalty=penalty)
        v['targets']+=sum(len(q['idx']) for q in z['tape'])
        v['paid']+=z['wire']+dict(coded=3,oracle=3+tr['observed'][0]['wire'],prior=6).get(mode,0)
for b in acq:
    print(b,'oracle acquisition',acq[b],'coded encoder centers',hintwork[b])
    for mode in w:
        v=stats[b,mode]
        print(mode,*[v[k] for k in ('paid','wire','row','penalty','calls','positions','targets','parses','recovered')])
    print('mix weighted expected duplex',sum(stats[b,m]['wire']*j for m,j in zip(('pack','single','reverse'),(17,13,13)))/43)
print('rotating fresh',sum(tr['fresh']['parses'] for tr in D))

