from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="1e41e54fc834442af5287009e2794b5e48f05b159c94cf08c3e6309ac9905f36"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='542fca463b9fe40c92a2d7f0f9f4f707bb017582c3ae32e097edaa7830dca55c'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('ANCESTOR_BASIS.md','ancestor_basis.py','test_ancestor_basis.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
