from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='f3d86fed3b2429d469f60043ab236410c0ff71a1b00669e99b625cf0cf6a4c37'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='bd400661bd5acea22845073a189f94424f42ac116e91ed72198540d29bffed30'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('OBSTRUCT.md','obstruct.py','test_obstruct.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
