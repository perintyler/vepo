from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='fd19aa150bbe33178e9053cc0f90130238096a709b17ee71670decd70c22a684'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='ebdab9518de360e5540c64cb216001f70e99a9534b4fdf0b808c809784d420b5'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('SUBSPACES.md','subspaces.py','test_subspaces.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
