from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="ed7aa4323f8ff26126a8f11f6c644e0513c32e2cd69e7ddfffd6c308d7bbead7"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='fbc766967d42c382e0fa59c121455980563ee875014a6138f3901a6e9ca67f29'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('FRAGMENTS.md','fragments.py','test_fragments.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
