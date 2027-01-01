from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='686f4e2d779dafc046c3fbac18e3b06a89a9324745e894468aa199d51ced0379'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='36a5cdda28c8722d3070d9d3a9dc91bf7d8fbbd5076cf21535d916f96c2f5836'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('GRADES.md','grades.py','test_grades.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
