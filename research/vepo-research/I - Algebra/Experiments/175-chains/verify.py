from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='4878c3bfddd7f644c53d5dad3d4b672b11bddad3bc07b0312bb35749e6a9c896'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='0e13b6bb530c29533de1af5ca56221ff298d15ab7933f509c98ed15897507ac8'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('CHAINS.md','chains.py','test_chains.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
