from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="d6de33845e248aba9f2320b2a3c204eafba3e9ea1a7234e50a03872f1db8379c"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='bfe711eaf8066e6114f832da6248780a459b658482cbae59d2e5f3f71bc45963'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('LINKED.md','linked.py','test_linked.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
