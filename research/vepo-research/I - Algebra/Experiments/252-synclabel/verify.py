from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='ceacf8967307fd5d5f27a926790cd88a1038c1a5cc25b2a7840f583e608fb4d4'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='6fd97900d2ecfb880df462abc23cf86e90ef6743e487805b120a55a209cff316'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('SYNCLABEL.md','synclabel.py','test_synclabel.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
