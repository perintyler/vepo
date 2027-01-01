from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="1e0ed7a467738006cabefba57924fd6d7af1ecf3035dd394eb639f356772b89f"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='b6e66f6c1bf475c810d27029ebe5764fa2c8a269496df8cb3bb440cf7e1dbd6e'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('GUARDS.md','guards.py','test_guards.py','git_replay.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
