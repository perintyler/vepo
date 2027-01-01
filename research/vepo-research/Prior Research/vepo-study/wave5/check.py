from integrate import *
import tempfile,shutil,os,concurrent.futures as cf
sys.path.insert(0,str(root/'wave3/product'))
from partition import freeze,split,take,Cursor
def jobs():
 yield 'base','original',{}
 for team in teams:
    choice={c:who(team,c) for c in files}
    yield team,'team',choice
    yield team+'-legacy','oldtests',choice
 receipts=read('receipts')
 for m in ['sol','luna']:
    a,b=m+'1',m+'4'
    bind=(receipts[a]['pin'],'suite-v1','python3.13')+tuple(receipts[who(b,c)]['pin'] for c in files)
    space=freeze(bind,4,[])
    for cur in split(Cursor(space,0,space.count),4):
        while (step:=take(space,cur)):
            x,cur=step
            yield m+'-mix-'+str(x),'mix',{c:who(b if x>>i&1 else a,c)for i,c in enumerate(files)}
def check(job):
 k,mode,choice=job
 with tempfile.TemporaryDirectory()as d:
    d=Path(d)
    for p in [*(base/'base').glob('*.py'),*(base/'held').glob('*.py'),base/'suite.py',base/'cross.py']:shutil.copy(p,d/p.name)
    for c,author in choice.items():
        for f in paths(c):
            if mode=='oldtests' and not f.startswith('test_'):continue
            p=base/'code'/author/f
            if p.exists():shutil.copy(p,d/f)
    p=sp.run([sys.executable,'-B','suite.py',mode],cwd=d,text=True,capture_output=True,timeout=45,env=dict(os.environ,PYTHONPATH='',VEPO_DATA_DIR=str(d/'state')))
    if p.returncode:raise RuntimeError((k,p.stderr[-500:]))
    return json.loads(p.stdout)
def ok(r):return r['n']>0 and not r['failed'] and not r['errors']
def alljobs():
 js=list(jobs())
 with cf.ThreadPoolExecutor(4)as pool:return {j[0]:v for j,v in zip(js,pool.map(check,js))}
if __name__=='__main__':
 results=alljobs()
 save('grades.json',results)
 for k,(r,_)in results.items():
    if '-mix-'not in k:print(k,{s:(v['n'],len(v['failed']),len(v['errors']))for s,v in r.items() if not ok(v)})
