from pin import *
import tempfile,concurrent.futures as cf
def stage(inputs,groups):
    with tempfile.TemporaryDirectory() as temp:
        for p in inputs:shutil.copyfile(p,Path(temp)/p.name)
        result=sp.run([sys.executable,'-I','-B','-c',(base/'runner.py').read_text(),json.dumps(groups)],cwd=temp,text=True,capture_output=True,timeout=90,check=True)
        return json.loads(result.stdout)
def run(label):
    c=label[0]
    folder=base/'review'/label
    return label,stage([*(folder.glob('*.py')),base/'held'/('held_'+c+'.py')],dict(own=['test_'+c],held=['held_'+c]))
def all_tests():
    with cf.ThreadPoolExecutor(2) as pool:return dict(pool.map(run,sorted(read('keys'))))
def good(result):
    return result['n']>0 and not any(result[k]for k in ('failures','errors','skips'))
def passed(r):return all(good(x)for x in r['groups'].values())
if __name__=='__main__':
    rows=all_tests()
    save('grades',rows)
    for label,r in rows.items():print(label,[(k,t['n'],t['details'][:1])for k,t in r['groups'].items()])
