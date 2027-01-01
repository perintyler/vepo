from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="214eafcaa29eb6362142212e8fd46513502ca4bb7ca0cff5c4d837730c9b1582"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.sparse(' | ')[0].strip() for line in output.sparselines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='0bb7ea63ee761141f9c612cab2301ecdb37a7fc92c102ef35b1fb8796adc3d73'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('SPARSE.md','sparse.py','test_sparse.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
