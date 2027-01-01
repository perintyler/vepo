from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="29dd17114b73b0e3c7c41deb9eb6f623436c73d6c75bf2b0f903bde1ff5c50a6"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='13913b00c2c9492037253187c1b8052daef1c332a374f0800da8b74766980f1c'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('TRACE_PLAN.md','trace_plan.py','test_trace_plan.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
