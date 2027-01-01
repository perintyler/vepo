from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="db7c699173078931cc7eca394189e035ae9b81e1bc5ac4d2fff74d95a6fe17bc"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='30b056c78e1644811977aae7d72041bceeed60449e17f0d261212f321f3048dc'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('DIRECTED.md','directed.py','test_directed.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
