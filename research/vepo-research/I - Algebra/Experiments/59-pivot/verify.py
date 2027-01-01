from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="d622e0e36158e8af850e7f8c978d84376c0733f1013c6612f417495ea446fe44"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='587a8c9d98a929db2f9a15427cbf1bb5c1e3c6db59e9c82b57853c2420137b5b'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('TRACE_TRIPLE.md','trace_triple.py','test_trace_triple.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
