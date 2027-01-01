import setup as s,sys,json
from setup import lab,call,save
s.init(lab/'runs'/sys.argv[1])
ids=json.loads((s.out/'ids.json').read_text())['ids']
p=call('suite','run','--no-capture','--no-sandbox',ids['guard'],'--','cargo','test','--locked','--offline','-j','1','-p','vepo-cli','--no-fail-fast',strict=False)
save(s.out/'suite.json',dict(id=ids['guard'],rc=p.returncode,tests=[l for l in p.stdout.splitlines() if l.startswith('test ')],diagnostics=p.stderr[-750:]))
print(p.returncode,p.stdout[-650:],p.stderr[-750:])
