from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='3b163e74e099a4ed33f4317a1d6c03d09bb34bc78f119c43bea1a187db54826a'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='e924311079b62580812c5c80ee9f595329a3c2fb07e01ad2050ad4414bb271d9'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('ONLINEVOTES.md','onlinevotes.py','test_onlinevotes.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
