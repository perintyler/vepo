from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="92451f38cf0e27e1a63dbccf9d919da6c4827c7de25589ad0cf3f1c007c8c313"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='ef3a770ca625b1ab64bfc70c751c8891844391f070efe72bcac5b92679b46633'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('DEFER.md','defer.py','test_defer.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
