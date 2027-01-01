from submit import *
def read(n):return json.loads((base/(n+'.json')).read_text())
teams=sorted({t for t,l in names.values()})
def members(team):return [k for k,(t,l)in names.items()if t==team]
def who(team,c):return next(k for k in members(team)if c in names[k][1])
def integrate(team,members):
 tag=prefix+team
 pins=[head(prefix+n) for n in members]
 if len(pins)==1:return pins[0]
 if not json.loads(cli("op","log","--ref",tag,"-l","1","--json")):cli('compose',*pins,'--as',tag,'--fail-on-conflict')
 pin=head(tag)
 assert '0 conflicts)' in cli('diff',pin).decode().splitlines()[0]
 return pin
if __name__=='__main__':
 receipts={}
 rows=[]
 shared=['queue_bench.py','queue_cases.py','queue_verify.py']
 for k in [*names,*teams]:
    people=[k] if k in names else members(k)
    pin=integrate(k,people)
    fs={}
    for author in people:
        for f in  files(names[author][1]):
            p=base/'submissions'/author/f
            if p.exists():fs[f]=verify(pin,f,p.read_bytes())
    receipts[k]=dict(pin=pin,files=fs)
    rows.append(dict(tag=k,deltas=[pin],paths=['scripts/'+f for f in shared]+[path(f)for f in sorted(fs)]))
    if k in names:rows.append(dict(tag='control-'+k,deltas=[pin],paths=[path(next(iter(fs))) if fs else 'scripts/queue_report.py']))
 save('receipts',receipts)
 save('batch',rows)
