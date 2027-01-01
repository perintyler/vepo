from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="a38b8d7925e413b78198045412e0feeffe090757b73e137288d9734285e4cc5c"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='d6de33845e248aba9f2320b2a3c204eafba3e9ea1a7234e50a03872f1db8379c'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('ONCE.md','once.py','test_once.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
