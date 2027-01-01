import sys,json
from pathlib import Path
from collections import Counter
from gather import gather
from table import C
X=Path(__file__).parent
data=json.loads((X/f'payload{sys.argv[1]}.json').read_bytes())
L=[line.split() for line in (X/f'test{sys.argv[1]}.txt').read_text().splitlines()[1:13]]
pins=[r[2] for r in L]
bases=[r[1] for r in L]
paths=['left.go','right.go']
orders=[[p] for p in paths]+[paths,paths[::-1]]
cols=[5,5,6,9,10,10]
inc=[{p:(cols[i%6]&s)<<(4*(i//6)) for s,p in zip((3,12),paths)} for i in range(12)]
ids={}
for j,p in enumerate(paths):
    for i,r in enumerate(data[0]['observed'][j]['report']['results']):
        ids[inc[i][p]]=r['files'][0]['digest']
assert len(ids)==len(set(ids.values()))==8
def frame(x):
    return json.dumps(x,separators=(',',':'),ensure_ascii=False)+'\n'
def size(x):return len(frame(x).encode())
def simulate(obs):
    def ask(group,order):
        k=orders.index(order)
        rows=[obs[k]['report']['results'][pins.index(pin)] for pin in group]
        msg=dict(report=dict(results=rows,tool='tree-sitter'),pools_created=0,parses=0)
        msg['wire']=size(dict(deltas=group,paths=order))+size(msg)
        return msg
    return ask
totals=Counter()
def verify(x,group,order):
    rep=ask(group,order)
    assert rep['report']==x['report']
    assert x['wire']==rep['wire'],(x['wire'],rep['wire'])
    assert 0<=x['parses']<10 and 0<=x['pools_created']<10
    if 'request_frame' in x:
        assert x['request_frame']==frame(dict(paths=order,deltas=group))
        assert json.loads(x['response_frame'])=={k:v for k,v in x.items() if k not in ('wire','request_frame','response_frame')}
        assert len((x['request_frame']+x['response_frame']).encode())==x['wire']
    totals['messages']+=1
modes=list(data[0]['result'])
for t,tr in enumerate(data):
    ask=simulate(tr['observed'])
    for z,o in zip(tr['observed'],orders):verify(z,pins,o)
    verify(tr['fresh'],pins,orders[t%4])
    for mode,z in tr['result'].items():
        for q in z['tape']:
            o=q['path']
            verify(q['answer'],[pins[i] for i in q['idx']],o if isinstance(o,list) else [o])
            totals[mode,'out']+=size(dict(paths=o if isinstance(o,list) else [o],deltas=[pins[i] for i in q['idx']]))
        totals[mode,'total']+=z['wire']
        if mode=='both':
            totals['first']+=z['tape'][0]['answer']['wire']
            totals['packed-recovery']+=z['wire']-z['tape'][0]['answer']['wire']
        v=gather(pins,bases,inc,ids,orders,ask,mode)
        for k in ('wire','reports','active','probes','calls'):assert v[k]==z[k]
print('sample',totals,flush=True)
status={m:Counter() for m in modes}
for a in range(4096):
    obs=[dict(report=dict(tool='tree-sitter',results=[data[0 if a>>i&1 else 1]['observed'][j]['report']['results'][i] for i in range(12)])) for j in range(4)]
    ask=simulate(obs)
    for m in modes:
        z=gather(pins,bases,inc,ids,orders,ask,m)
        assert z['reports']==[x['report'] for x in obs]
        status[m].update({k:z[k] for k in ('calls','probes','wire')})
print('composed',status,C)

