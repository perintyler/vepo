from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='36a5cdda28c8722d3070d9d3a9dc91bf7d8fbbd5076cf21535d916f96c2f5836'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='28ffd714f52954f1009f306542947add3d80a7cde459f4b01a21893ad0746bb1'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('FORCED.md','forced.py','test_forced.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
