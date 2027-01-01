import json
from pathlib import Path
p=Path(__file__).parent
for old,new in [('native767','native'),('native755','extra')]:
    before=json.loads((p.parent/old/'native.log').read_text())
    after=json.loads((p/(new+'.log')).read_text())
    assert before['audit']['status']=='optimal'
    assert after['audit']['status']=='verified'
    before['audit']['status']='verified'
    assert before==after
    print(old,new,after['distance'],after['status'],after['actual'])
