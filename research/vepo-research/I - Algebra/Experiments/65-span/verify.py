from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="ce7bc342e4edca539b597c8b2fc3fc8ad369e64eef924f46c501d9799ba42de1"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='ada739d87c6fa2bce37984c5c2eeb04b8b127be939d9a8cf5550a46dc54c045d'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('TRACE_VERIFY.md','trace_verify.py','test_trace_verify.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
