from pins import *
from itertools import permutations
from concurrent.futures import ThreadPoolExecutor
branches=dict(S='union',M='clockcase',C='selector',R='portfolio')
def git(*args):return sp.check_output(['git',*args])
def run():
    pins={k:(root/(v+'.id')).read_text().strip()for k,v in branches.items()}
    commits={k:json.loads((root/(v+'.export')).read_bytes())['commit'] for k,v in branches.items()}
    source=read('standalone')['parent']
    expected={}
    for k,h in commits.items():
        for f in git('diff','--name-only',source,h).decode().splitlines():
            assert f not in expected
            expected[f]=dict(owner=k,sha=sha(git('show',h+':'+f)),executable=git('ls-tree',h,f).startswith(b'100755 '))
    verified={}
    def check(f):
        row=json.loads(cli('read',pin,f,'--json'))
        assert row['delta_id']==pin and row['path']==f
        assert sha(row['content'].encode())==expected[f]['sha'] and row['executable']==expected[f]['executable'],f
        return f
    with ThreadPoolExecutor(3)as pool:
        for perm in permutations(pins):
            key=''.join(perm)
            tag='three.psur2dmR-combined-verified' if key=='SMCR' else prefix+'order-'+key
            if not head(tag):cli('compose',*(pins[k]for k in perm),'--fail-on-conflict','--as',tag)
            pin=head(tag)
            stat=cli('diff',pin,'--stat').decode().splitlines()
            assert '0 conflicts)'in stat[0] and {l.split('|')[0].strip()for l in stat[1:-1]}==set(expected)
            assert set(pool.map(check,expected))==set(expected)
            verified[key]=pin
            print(key,pin[:12],flush=True)
    save('composition',dict(branches=branches,commits=commits,pins=pins,files=expected,verified=verified))
if __name__=='__main__':run()
