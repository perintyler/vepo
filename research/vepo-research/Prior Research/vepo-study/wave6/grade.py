from integrate import *
import tempfile,shutil,concurrent.futures as cf,os
def run(team):
 with tempfile.TemporaryDirectory()as tmp:
    d=Path(tmp)
    for f in (base/'held').glob('*.py'):shutil.copy(f,d/f.name)
    for c in 'ABCD':
        for f in files(c):
            p=base/'submissions'/who(team,c)/f
            if p.exists():shutil.copy(p,d/f)
    p=sp.run([sys.executable,'-B','-c',(base/'suite.py').read_text()],cwd=d,env=dict(os.environ,PYTHONPATH=''),text=True,capture_output=True,check=True)
    return json.loads(p.stdout)
def run_all():
 with cf.ThreadPoolExecutor(2)as pool:return dict(zip(teams,pool.map(run,teams)))
if __name__=='__main__':
 g=run_all();save('grades',g)
 for t,(results,u)in g.items():print(t,[(k,x['n'],x['bad'][:1])for k,x in results.items()])
