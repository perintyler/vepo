from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="3d7a1ecd780ad589e81b328e6531e07569fff1876f3c61500606de431d4ecd33"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='84a07e4170973ee70bd25d9bc2dc07c0a3cd38ec26819cb70f56c499266e633e'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('CURVATURE.md','curvature.py','test_curvature.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
