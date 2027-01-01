from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="672c238ffb55956862d3ab72bb0def75e4edaaf3f77df85347eef45f8239ab84"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='10e1528cedd1e7215204c26bbfcb2662c5e13f2eca05915cdb5329d40328ee83'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('FOOTPRINTS.md','footprints.py','test_footprints.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
