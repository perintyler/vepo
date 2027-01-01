from bind import *
def members(team):
    return [k for k,(a,n,_) in names.items()if a+str(n)==team]
teams=sorted(set(a+str(n)for a,n,_ in names.values()))
def files(k):
    return sorted(p.stem for p in (base/'scored'/k).glob('*.py'))
def verify(k,pin,letters,graph):
    letters=letters+(['frontier']if graph else [])
    for c in letters:
        leaf=json.loads(cli('read',pin,path(c),'--json'))
        p=base/'frontier.py' if c=='frontier' else next(base.glob('scored/'+k+'/'+c+'.py')) if k in names else next(base/'scored'/z/(c+'.py')for z in members(k)if c in files(z))
        assert not leaf['executable'] and leaf['content'].encode()==p.read_bytes(),(k,c)
    return request(k,pin,letters)
if __name__=='__main__':
    rows=[request('baseline',(root/'union.id').read_text().strip(),[])]
    for k,(a,n,_) in names.items():
        letters=files(k)
        pin=submit(k,letters)
        rows.append(verify(k,pin,letters,a=='graph'))
        rows.append(dict(tag='control-'+k,deltas=[pin],paths=[path(letters[0])]))
    for team in teams:
        group=members(team)
        pin=integrate(team,group)
        letters=sorted(c for k in group for c in files(k))
        rows.append(verify(team,pin,letters,team.startswith('graph')))
    save('batch.json',rows)
