from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='aae64ead9d6bbc7c490221c0c1d879320d000041e8f0a48d61e43d40f28d63b8'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='d27d1a9d640e5053bcfec8e8d715aa3363b3d56a09c14b2b490299a8ee7ef1a0'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('CONSORTIUM.md','consortium.py','test_consortium.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
