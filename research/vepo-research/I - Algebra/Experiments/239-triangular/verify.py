from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='bd400661bd5acea22845073a189f94424f42ac116e91ed72198540d29bffed30'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='b8d3d3f2573243a69da2441c7f044c66edb0b3e4093bb3fff0d0d14476cc15b8'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('TRIANGULAR.md','test_triangular.py','triangular.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
