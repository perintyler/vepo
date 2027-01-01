from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="10e1528cedd1e7215204c26bbfcb2662c5e13f2eca05915cdb5329d40328ee83"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='92451f38cf0e27e1a63dbccf9d919da6c4827c7de25589ad0cf3f1c007c8c313'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('GAME.md','game.py','test_game.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
