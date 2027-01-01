from pathlib import Path
import json
p=Path(__file__).parent
a,b=[json.loads((p/(f+'.log')).read_text()) for f in ('native','other')]
assert a['frontier']==b['frontier'] and len(a['frontier'])==6
assert a['before']==b['before'] and a['retained']==b['retained'] and len(a['retained'])==196
assert len(a['changed_paths'])==11 and len(b['changed_paths'])==12
for d,c in [(a,[11,2092,16]),(b,[12,2085,16])]:
    assert d['cost']==c and d['status']=='optimal' and d['count']==1
    assert next(q for q in d['frontier'] if q['cost']==c)['weights'] is None
    prev=next(j for t,paths,j in [json.loads(l[8:]) for l in (p.parent/'front669/native.log').read_text().splitlines() if l.startswith("checked ")] if t==c)
    assert d['source']==prev and not d['source']['failed']
    print('ok',c,d['source']['image'])
