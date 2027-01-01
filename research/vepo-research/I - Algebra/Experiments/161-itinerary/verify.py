from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='6c008842749a91bc561cdaea8c7e3ab914a8f580835c9bcc93beb5edbadd02b9'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='a2d56b5b12d8e2ec7140c42abe1c807bc87cecdc6578cac4f057d95cf956d431'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('ITINERARY.md','itinerary.py','test_itinerary.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
