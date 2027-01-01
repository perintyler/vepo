from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='43a18b2360f84ed81ab97c666a3304eafbaccb027adbb1c9f00ea34b6495c0f7'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='6e78d1b8dc21671d3dfc95d87379a723c082c368ddf043ebcdda344d4f189d7f'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('DIALOGUE.md','dialogue.py','test_dialogue.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
