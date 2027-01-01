from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="f01e66dd09cf64219a17f940f0497b12896a1c1e438fd917b808aa7e50fab2b2"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='b4f402727c281ba495df052338993f7a1a253fa9e9a3af910f3e0266105442f2'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('MINIBUCKET.md','minibucket.py','test_minibucket.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
