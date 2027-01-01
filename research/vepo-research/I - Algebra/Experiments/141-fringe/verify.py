from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='16a1fd25e9e4c8fc8666c33175e19f5fe879866b95bf5defbe8be9a3b7a5b6fe'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='3fee6c5f2ebb308c724cabb448ce27c33ab3cd7572500312890376a3e5aab642'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('FRINGE.md','fringe.py','test_fringe.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
