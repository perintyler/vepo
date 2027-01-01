from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='c208180b8ac6ce846b251d5bd1b809499304c677a7650fec5900b87a1a4478e2'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='46f0c4cd99cb5494c28eca3191b7e3c988b46d8bbcdcf67fa35c60d0ad20b6e2'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('BULK.md','bulk.py','test_bulk.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
