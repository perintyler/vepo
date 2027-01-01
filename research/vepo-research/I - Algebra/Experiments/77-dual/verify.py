from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="df69e260438f1a0bbdcef6dbffa618e0485e6dac9aafbaf685f2bccf9a591eef"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='214eafcaa29eb6362142212e8fd46513502ca4bb7ca0cff5c4d837730c9b1582'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('CERTIFY.md','certify.py','test_certify.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
