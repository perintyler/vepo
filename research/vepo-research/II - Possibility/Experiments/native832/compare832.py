from pathlib import Path
import json,sys
E=Path(sys.argv[1])
r=[json.loads(s) for s in (E/'sweep.log').read_text().splitlines()]
assert len(r)==26
for i,name in enumerate(['native','custom']):
    a=json.loads((E/(name+'.log')).read_text())
    print(name,a['status'])
    assert a['status']=='optimal' and a['audit']['status']=='verified'
    assert [(p['edits'],p['labelled_bytes'],p['ties']) for p in a['frontier']]==list(map(tuple,r[i]['front']))
    assert [j for j,p in enumerate(a['frontier']) if not p['supported']]==r[i]['miss']
    assert a['edits']==len(a['xor'])==a['max_edits']==[425,411][i]
    assert a['ties']==[6,36][i] and a['actual'][1:]==[[33313,426],[32582,409]][i]
    assert a['search']==r[i]['work']
    print(a['actual'],a['ties'],a['edits'],len(a['audit']['flips']),a['search']['pairs'])
print('totals',sum(len(a['front']) for a in r),sum(len(a['miss']) for a in r))
for key in ['nodescan','term','pairs','degrees','extend','cells','keep','internal','search']:
    print(key,sum(a['work'].get(key,0) for a in r),max(a['work'].get(key,0) for a in r))
