from pathlib import Path
from collections import Counter
import json,re
from logic import apply,sparse
here=Path(__file__).parent
def shape(s):return re.split(rb'\b([qf])(?!unc\b)\w{1,62}\b',s)
def verify(n):
    raw=json.loads((here/f'payload{n}.json').read_bytes())
    log=json.loads((here/f'payload{n}.ledger').read_bytes())
    assert [r['request']['id'] for r in log]==list(range(1,77))
    assert [r['request']['id'] for r in log if r['response']['result'].get('isError')]==[69]
    queue=iter(log[1:])
    ids={}
    anchors={}
    records={}
    cost=Counter()
    families=[Counter(),Counter()]
    for tag in ['matrix','repeat','controls','wrong','loss','restored','changed_recipe','missing_path','after']:
        rec=raw[tag]
        client=rec['adapter']
        assert client['report']==rec['cold']['report']==rec['warm']['report']
        cost.update(cold=rec['cold']['parses'],warm=rec['warm']['parses'])
        for j,(e,t) in enumerate(zip(client['events'],client['report']['results'],strict=True)):
            assert e['pin']==t['delta_id']
            pin=e['pin']
            cost['occurrences']+=1
            if e.get('reject')!='scope':
                a=next(queue)
                assert a['request']['params']['arguments']==dict(delta=pin,path='case.go')
                if 'read_failure' in e:assert t['status']=='unavailable' and a['request']['id']==69
                else:
                    v=a['response']['result']['structuredContent']
                    assert v['delta_id']==pin and v['digest']==t['files'][0]['digest']
                    data=v['content'].encode()
                    assert records.setdefault(pin,data)==data
            if 'anchor' in e:
                assert e['source']==pin
                anchors[pin]=data
                cost['probe']+=1
            if 'base' in e:
                parent=anchors[e['base']]
                E=[(l,r,v.encode()) for l,r,v in e['edits']]
                actual=apply(parent,E)
                assert (actual!=data)==(tag=='wrong')
                if tag!='wrong':
                    truth=shape(parent)==shape(data)
                    assert truth==('source' in e)
                    if tag=='matrix':
                        m=families[int(j>=19)]
                        no=Counter()
                        assert sparse(len(parent),parent.__getitem__,E,no)
                        old=list(re.finditer(rb'\bq\w+',parent))
                        new=list(re.finditer(rb'\bq\w+',data))
                        diff=[(a.start()+1,a.end(),b[0][1:]) for a,b in zip(old,new,strict=True) if a[0]!=b[0]]
                        assert apply(parent,diff)==data
                        simple=Counter()
                        assert sparse(len(parent),parent.__getitem__,diff,simple)
                        assert not simple['gap']
                        m.update(n=1,scan=len(data),old=no['old']+no['ins'],indexed=e['work']['raw']+no['ins']+e['splice']['old'],
                                 decoded=e['work']['decoded'],learned=e['work'].get('u',0),direct=simple['old']+simple['ins'],
                                 supplied=len(E),rekey=len(diff),locate=len(parent)+len(data))
            if 'source' in e:
                assert t['status']=='clean' and shape(anchors[e['source']])==shape(data)
                cost['projected']+=1
            else:
                assert e['reject'] and e['native']['report']['results']==[t]
                cost.update(fallback=1,native=e['native']['parses'])
            t['delta_id']=ids.setdefault(pin,len(ids))
    assert next(queue,None) is None and len(ids)==len(set(records.values()))==33
    print(n,dict(cost),[dict(m) for m in families])
    return [raw[k]['adapter']['report'] for k in sorted(raw)]
assert verify(1)==verify(2)
