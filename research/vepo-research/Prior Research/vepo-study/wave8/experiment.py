from pin import *
import ast,tempfile,concurrent.futures as cf
original=['test_proc_sampler.'+x for x in ('ParseTest','TrackerTest','SamplerTest','TreeTrackerTests')]+['test_bench_guard.JudgeTest','test_bench_guard.BenchGuardTests','test_queue_bench','test_replay_trace']
def cases(c):
    node,=ast.parse((common/'variants'/(c+'.py')).read_text()).body
    rows=ast.literal_eval(node.value)
    assert len(rows)==6
    return rows
def key(c,i):return c+str(i)
def attempt(inputs,groups):
    with tempfile.TemporaryDirectory()as name:
        tmp=Path(name)
        for f,raw in inputs.items():(tmp/f).write_bytes(raw)
        p=sp.run([sys.executable,'-I','-B','-c',(common/'runner.py').read_text(),json.dumps(groups)],cwd=tmp,env=dict(os.environ,VEPO_DATA_DIR=str(tmp/'state')),capture_output=True,text=True,timeout=45,check=True)
        return json.loads(p.stdout)
def loaded():
    files={p.name:p.read_bytes()for p in (common/'base').glob('*.py')}
    for k in authors:
        for f,raw in submitted(k).items():files[Path(f).name]=raw
    return files
def suite_names():
    return {name:[Path(path(k,c)).stem]for name,(k,c)in read(base/'key.json').items()}
def variants():
    raw=loaded()
    for c in mods:
        p=mods[c]+'.py'
        src=raw[p].decode()
        for i,(title,old,new,witness)in enumerate(cases(c)):
            assert old and src.count(old)==1 and old!=new
            code=src.replace(old,new)
            compile(code,p,'exec')
            test='witness_'+key(c,i)
            compile(witness,test,'exec')
            yield key(c,i),title,p,code.encode(),test,witness.encode()
def collect():
    core=loaded()
    variants_list=list(variants())
    for label,title,p,code,test,witness in variants_list:core[test+'.py']=witness
    ref=attempt(core,dict(original=original,**{n:[t]for n,_,_,_,t,_ in variants_list}))
    def check(row):
        n,title,p,code,test,witness=row
        data=attempt({**core,p:code},dict(original=original,**{n:[test]}))
        return n,dict(name=title,sha=sha(code),**data)
    with cf.ThreadPoolExecutor(3)as pool:return dict(ref=ref,mutants=dict(pool.map(check,variants_list)))
def good(row):return bool(row['n']) and not row['errors'] and not row['failures']and not row['skips']
def scoreable(r):
    return [n for n,m in r['mutants'].items()if good(r['ref']['groups'][n]) and not good(m['groups'][n]) and not m['groups'][n]['skips'] and good(m['groups']['original'])]
def pool_tests():
    core=loaded()
    ref=attempt(core,suite_names())
    def check(row):
        n,title,p,code,test,witness=row
        return n,attempt({**core,p:code},suite_names())
    with cf.ThreadPoolExecutor(3)as pool:return dict(ref=ref,mutants=dict(pool.map(check,variants())))
if __name__=='__main__':
    if sys.argv[1]=='filter':
        r=collect();save(base/'filter.json',r)
        print('survive',scoreable(r))
        print('invalid reference',[(k,v['details'][:1])for k,v in r['ref']['groups'].items()if not good(v)])
        print('no witness',[n for n,x in r['mutants'].items()if good(x['groups'][n])])
    else:
        r=pool_tests();save(base/'pool.json',r)
        for k,v in r['ref']['groups'].items():print(k,v['n'],v['details'][:2],[m for m,t in r['mutants'].items()if not good(t['groups'][k])])
