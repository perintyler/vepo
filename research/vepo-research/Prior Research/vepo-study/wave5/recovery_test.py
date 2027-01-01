from check import *
def replay():
    out={}
    for k in ['v5a0','v5a4','v5a7']:
        d=base/'repair'/k
        for c in names[k][1]:
            f,t=paths(c)
            if not (d/t).exists():continue
            pair=[]
            for after in (False,True):
                with tempfile.TemporaryDirectory()as tmp:
                    tmp=Path(tmp)
                    for p in [*(base/'base').glob('*.py'),*(base/'held').glob('*.py'),base/'suite.py',base/'cross.py',d/t]:
                        shutil.copy(p,tmp/p.name)
                    if after:shutil.copy(d/f,tmp/f)
                    r=sp.run([sys.executable,'-B','suite.py','mix'],cwd=tmp,env=dict(os.environ,PYTHONPATH=''),text=True,capture_output=True,check=True)
                    a,u=json.loads(r.stdout)
                    pair.append(dict(held=ok(a['held'+c]),own=ok(a['new'+c]),time=u))
            out[k+c]=pair
    return out
if __name__=='__main__':
    results=replay()
    save('recovered.json',results)
    print(results)
