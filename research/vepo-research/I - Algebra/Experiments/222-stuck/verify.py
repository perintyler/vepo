from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='9a93e7c4960918305a0e4b0b1d1a70ea61a1c25061de3d0aeb73896b3af02ca5'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='5a4d92eff67e317048051af8daffc7f14e1e329d15011a26002e5d0c9590916f'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('STUCK.md','stuck.py','test_stuck.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
