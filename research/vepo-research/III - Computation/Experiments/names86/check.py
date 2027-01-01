import json,re,sys
from pathlib import Path
from collections import Counter
here=Path(__file__).parent
def trial(n):
    raw=json.loads((here/f'payload{n}.json').read_bytes())
    log=json.loads((here/f'payload{n}.ledger').read_bytes())
    assert [r['request']['id'] for r in log]==list(range(1,103))
    assert [r['request']['id'] for r in log if r['response']['result'].get('isError')]==[71]
    queue=iter(log[1:])
    ids={}
    anchors={}
    reports={}
    cost=Counter()
    for key in ['matrix','repeat','loss','restored','controls','controls_repeat','changed_recipe','missing_path','after']:
        r=raw[key]
        a=r['adapter']
        assert r['cold']['report']==r['warm']['report']==a['report']
        cost.update(cold=r['cold']['parses'],warm=r['warm']['parses'])
        for e,t in zip(a['events'],a['report']['results'],strict=True):
            cost.update(occurrences=1)
            assert e['pin']==t['delta_id']
            if e.get('reject')!='scope':
                rec=next(queue)
                arg=rec['request']['params']['arguments']
                assert arg==dict(path='case.go',delta=e['pin'])
                if 'read_failure' in e:assert rec['request']['id']==71 and t['status']=='unavailable'
                else:
                    x=rec['response']['result']['structuredContent']
                    assert arg['delta']==x['delta_id'] and x['digest']==t['files'][0]['digest']
                    data=x['content'].encode()
                    shape=tuple(re.split(rb'\b([qf])(?!unc\b)\w{1,62}\b',data))
            if 'anchor' in e:
                cost.update(probes=1)
                assert e['pin'] not in anchors
                anchors[e['pin']]=(shape,'reject' in e)
            if 'source' in e:
                assert anchors[e['source']]==(shape,False)
                assert t['status']=='clean'
                cost.update(projected=1)
            else:
                if 'refusal' in e:assert anchors[e['refusal']]==(shape,True)
                cost.update(native=e['native']['parses'],fallback=1)
                assert e['reject'] and e['native']['report']['results']==[t]
            t['delta_id']=ids.setdefault(e['pin'],len(ids))
        reports[key]=a['report']
    assert len(ids)==44 and len(anchors)==9 and next(queue,None) is None
    print(n,dict(cost))
    return reports
assert trial(1)==trial(2)
