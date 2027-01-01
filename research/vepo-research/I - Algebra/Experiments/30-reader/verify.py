from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="118671d3c3d9573e8e4b50c4c858b9649d3e8da6f63f0512aa17f8ec3456f538"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='c20f08c8dfcc2d7edcc1a14727fd0154d197b56f7a20673ef44e4a26bf4898c4'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('ROW_HINT.md','row_hint.py','test_row_hint.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
