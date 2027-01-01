from pathlib import Path
import json
base=Path(__file__).parent
def audit(i):
    tr=json.loads((base/f'payload{i}.json').read_text())
    assert [r['tag'] for r in tr if not r['ok']]==['outside-base']
    assert [r['tag'] for r in tr if r['weak_diff']]==['same-size']*3+['outside-base']
    prev={}
    total={}
    decisions=[]
    for row in tr:
        k=row['tag']
        c=row['cost']
        if k!='outside-base':
            for a,v in c.items():total[a]=total.get(a,0)+v-prev.get(a,0)
        prev=c
        decisions.append((k,row['i'],row['ok'],row['hit'],row['weak_diff'],row['hot']['parses'],row['cold']['parses']))
    print(i,total)
    return decisions
assert audit(1)==audit(2)
