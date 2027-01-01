from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='454017148d040046b16223844507a5a59b1264efb8d38efba89b6569cc0d5c63'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='dce14676857399da447ce501d0ddf8f92eecf770761dca2fbff01775d0b5baf9'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('ENRICH.md','enrich.py','test_enrich.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
