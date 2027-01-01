from check import SCOPES,verdict,factors
from pathlib import Path
import json
p=Path(__file__).resolve().parent
original=json.loads((p/'fixture.json').read_text())
assert list(original['factors'].values())==list(map(list,SCOPES))
evidence=json.loads((p/'../../space/run-03/evidence.json').read_bytes())
assert len(evidence['oracle_rows'])==256
for i,r in enumerate(evidence['oracle_rows']):
 assert r['mask']==i
 statuses=[]
 for scope,table in factors():
  index=sum(((i>>v)&1)<<j for j,v in enumerate(scope))
  statuses.append(table[index])
 assert max(statuses,key='PUF'.index)==verdict(i)==dict(conflict='F',fail='F',unknown='U',**{'pass':'P'})[r['outcome']]
print('All 256 recorded verdicts agree with factor encoding.')
