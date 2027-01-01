from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='0c99da73489d1a3c0cda086ba87d904f7c5a7220852fd548379b43c77e49512e'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='3b163e74e099a4ed33f4317a1d6c03d09bb34bc78f119c43bea1a187db54826a'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('OBLIVIOUS.md','oblivious.py','test_oblivious.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
