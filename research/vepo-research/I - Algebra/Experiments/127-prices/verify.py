from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="41fdc8ef955027e51263f33c85688786f5323589c33a43520b5472097811079f"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='5ff0888c10274d314703dd84eda4098ebb0b7b2100a947c3425b8d97bbafcada'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('PRICES.md','cert3.json','cert4.json','prices.py','test_prices.py','verify_prices.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
