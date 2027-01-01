from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='54147e8a02521435600432ccf7d2b033001c08acb0422c3f81f9b146b8483586'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='c6e2a7f9efbe5aae9158ea021f06ddfbcfd59c3d89894dc5221fec47adaf39dd'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('BYPASS.md','bypass.py','test_bypass.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
