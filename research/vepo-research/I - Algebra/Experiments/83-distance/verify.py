from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="c52637bfaea15cd479809dbada6dba222fe6846e7243dc508b1a50672d6f1861"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='e74331b402ce668c771f4ffbe2a466c4c251ad121889aa640234fc39bb7f7b43'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('RECOVER.md','recover.py','test_recover.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
