from pins import *
import resource
test='crates/vepo-cli/tests/check_script.rs'
def invoke(args,env):
    p=sp.run(args,env=env,capture_output=True,text=True,errors='replace',timeout=100)
    return dict(code=p.returncode,stdout=p.stdout,stderr=p.stderr)
def run(final=False):
    tree=base/'tree'
    env={k:v for k,v in os.environ.items() if not k.startswith(('GIT_','CHECK_','VEPO_'))}
    env.update(CARGO_NET_OFFLINE='true',CARGO_MANIFEST_DIR=str(tree/'crates/vepo-cli'))
    deps=Path('target/debug/deps').resolve()
    lib=next(deps.glob('libtempfile-*.rlib'))
    results={}
    for t in (['final'] if final else 'cd'):
        src=(base/'final'if final else base/'submissions'/t)/test
        results[t+'fmt']=invoke(['rustfmt','--check','--edition','2021',src],env)
        exe=tree/('test'+t)
        r=invoke(['rustc','--test','--edition','2021','-Dwarnings','-L','dependency='+str(deps),'--extern','tempfile='+str(lib),src,'-o',exe],env)
        results[t+'build']=r
        if r['code']:continue
        for i in (['base','final']if final else ['base','a','b']):
            d=base/i if i in ['base','final']else base/'submissions'/i
            shutil.copytree(d/'scripts',tree/'scripts',dirs_exist_ok=True)
            r=invoke([exe,'--test-threads=2'],env)
            results[i+t]=r
            print(i+t,r['code'],flush=True)
    u=resource.getrusage(resource.RUSAGE_CHILDREN)
    results['resources']=dict(cpu=u.ru_utime+u.ru_stime,rss=u.ru_maxrss)
    save('finaltests'if final else 'runs',results)
if __name__=='__main__':run(len(sys.argv)>1)
