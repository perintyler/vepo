from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='ae2c174b8eedc2e80832d01f9bf5d7118c423081494a8eb366bf8a06df50d23a'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='fa20e2a935145aa14e3d5bfeca0016e0b5850ba1cdf8f574db25d0830fb04831'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('CHANNELS.md','channels.py','test_channels.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
