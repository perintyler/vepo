from pathlib import Path
import json,ast
home=Path(__file__).parent
prior=home.parent/'saturate781'
timeline=(prior/'scope.log').read_text().splitlines()
n=int(timeline[0].split()[1])
loss=int(next(x for x in timeline if x.startswith('result ')).split('} (')[1].split(',')[0])
pairs=[sorted(ast.literal_eval(x[x.index('['):])) for x in timeline if x.startswith('winner ')]
images={x.split()[-1] for x in (prior/'audit.log').read_text().splitlines() if x.startswith('verified ')}
assert len(images)==len(pairs)==2
for prefix in ('stage','other'):
    obj=json.loads((home/(prefix+'.log')).read_text())
    print(prefix,obj['status'],obj.get('limit'))
    if obj['status']=='unknown':continue
    assert obj['status']=='optimal' and obj['disagreement']==loss and obj['population']==n
    assert obj['lex_ties']==obj['loss_ties']==2 and obj['bill']==obj['budget']==65536 and obj['distance']==426
    assert sorted(x['xor'] for x in obj['examples'])==sorted(pairs)
    assert {x['audit']['source']['image'] for x in obj['examples']}==images
    print(obj['votes'],obj['leaves'],sum(i.get('pairs',0) for i in obj['leaves']))
