from pathlib import Path
import json
here=Path(__file__).parent
def trial(n):
    raw=json.loads((here/f'payload{n}.json').read_text())
    log=json.loads((here/f'payload{n}.ledger').read_text())
    assert [r['request']['id'] for r in log]==list(range(1,84))
    assert [r['request']['id'] for r in log if r['response']['result'].get('isError')]==[75]
    for r in log[1:]:
        if r['request']['id']==75:continue
        assert r['request']['params']['arguments']['delta']==r['response']['result']['structuredContent']['delta_id']
    ids={}
    anchors=set()
    reports={}
    total=cold=warm=probes=fallback=0
    for key in ['matrix','repeat','complex','complex_repeat','loss','restored','off_template','changed_recipe','missing_path','guard']:
        r=raw[key]
        a=r['adapter']
        assert r['cold']['report']==r['warm']['report']==a['report']
        cold+=r['cold']['parses']
        warm+=r['warm']['parses']
        for e,t in zip(a['events'],a['report']['results'],strict=True):
            total+=1
            assert e['pin']==t['delta_id']
            if 'anchor' in e:
                probes+=1
                if not e.get('reject'):anchors.add(e['pin'])
            if 'source' in e:
                assert e['source'] in anchors
                l,h=e['interval']
                assert l<=e['weight']<=h and not e.get('reject')
            else:
                fallback+=e['native']['parses']
                assert e['reject']
            t['delta_id']=ids.setdefault(e['pin'],len(ids))
        reports[key]=a['report']
    assert len(ids)==34 and len(anchors)==8
    print(n,total,cold,warm,probes,fallback)
    return reports
assert trial(1)==trial(2)
