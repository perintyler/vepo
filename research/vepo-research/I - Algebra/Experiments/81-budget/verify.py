from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="f5c9d77aa68d8a5000323003b92f977ad585c317f6f56d9f1e9322fbd3f23251"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='74e131a99b581e63292bf72121a7b8b019f1d48aeb2425fe4c17fd7892303802'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('BUDGET.md','budget.py','test_budget.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
