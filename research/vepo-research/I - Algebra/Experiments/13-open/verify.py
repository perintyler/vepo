from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="f4d6ab73282475e3fcef70f1f6b048f0bab4f9bfc84b1bb0f17a90600b074eb9"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='b9ef6cf7d8d498fe94fbd989735dfe4d4e57e935388a580602786e8a487c824d'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('LINE_PLAN.md','line_plan.py','test_line_plan.py','git_line_plan.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
