import json,sys,re
from pathlib import Path
from collections import Counter
def audit(i):
    root=Path(__file__).parent
    o=json.loads((root/f'payload{i}.json').read_bytes())
    led=o['ledger']
    m=o['meta']
    stats=Counter()
    for line in (root/f'ops{i}.txt').read_text().splitlines():
        pin,data=line.split('|',1)
        if pin in m['pins']:
            stats.update(op['op']['kind'] for op in json.loads(data))
    seen={}
    seq=[]
    for t,c in enumerate(o['trace']):
        active=set()
        origin=False
        z,=c['result']['fused']['chunks']
        baseline,=c['result']['queue']['chunks']
        assert len(z['tape'])==len(baseline['tape'])
        for p,u in zip(z['tape'],baseline['tape']):
            a,x,e=p['row'],p['x'],p['bridge']
            name=chr(97+x//3)+'/'+chr(97+x%3)+'/leaf.go'
            seq.append((t,a,x,(e or {}).get('reject')))
            v=p['reply']['report']['results'][0]
            assert p['reply']['report']==u['reply']['report']
            if e:
                assert a in active and origin
                assert e['pin']==[m['pins'][a],name,m['cas'][a][str(x)]]
                why=e.get('reject','success')
                stats[why]+=1
                if 'index' in e:
                    l=led[e['index']]
                    assert l['request']['params']['arguments']==dict(path=name,delta=m['pins'][a])
                    if why=='read':assert v['status']=='unavailable' and 'CAS error' in v['error']
                    else:
                        s=l['response']['result']['structuredContent']
                        assert s['digest']==v['files'][0]['digest']==e['pin'][-1] and not v['files'][0]['executable']
                        stats['readbytes']+=len(s['content'].encode())
                if why=='success':
                    assert v['status']=='clean'
                    assert re.fullmatch(r'package p\nvar q\d+ int\nvar marker int\n',s['content'])
                    if 'anchor' in e:seen[tuple(e['pin'])]=t
                    assert tuple(e['source']) in seen
                elif why=='guard':assert v['status']=='parse_error'
            else:
                err=v.get('error','')
                if not err or 'CAS error' in err:
                    origin=True
                    active.add(a)
                elif 'missing Git object' in err and any(k in err for layer in m['layers'] for k in layer):
                    active.add(a)
        print(t,z.get('parses',0),baseline.get('parses',0),z.get('symbolic',0))
    print(stats)
    return seq
assert audit(3)==audit(4)
print('schedule agreement')
