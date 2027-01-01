from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='40ae9a40f080c408690c94984576a5c44360c672f030b93bf6516f7f83812922'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='3f306248cd831bc709cf4b9b3b86b90ae748f9a4d3dfc21d2cbb26392356b971'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('LOCALCHOICE.md','localchoice.py','test_localchoice.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
