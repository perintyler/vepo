from teams import *
import concurrent.futures as cf
def run(name):
    p=sp.run([sys.executable,'-B',str(base/'run.py'),'scored/'+name],capture_output=True,text=True)
    if p.returncode:raise ValueError(p.stderr)
    return json.loads(p.stdout),json.loads(p.stderr)
if __name__=='__main__':
    with cf.ThreadPoolExecutor(3) as pool:
        grades=dict(zip(names,pool.map(run,names)))
    save('grades.json',grades)
    print({k:v[0]for k,v in grades.items()})
