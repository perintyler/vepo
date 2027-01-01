from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='3ff13b715b4d64fdb7023ae0e10ffbf3471a630db32dd7c8c699949c09d94658'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='f6b9c231a005fad25935442f05e618dfdc075352ca3babce777db4f2affe862a'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('ROLES.md','roles.py','test_roles.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
