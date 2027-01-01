from pathlib import Path
import json
rows=Path(__file__).with_name('audit.log').read_text().splitlines()
assert len(rows)==14 and rows[-1]=='distinct 6'
images=[]
for j in range(2,13,2):
    item=json.loads(rows[j][6:])
    s=item['source']
    assert not s['failed'] and s['inverse_feasible']
    images.append(s['image'])
    print(s['paths'],s['size'],len(s['hidden_differences']),s['image'][:12],len(item['flips']))
assert len(set(images))==6
