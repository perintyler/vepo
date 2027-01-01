from matrix import *
run_tests="""import json,sys,unittest,resource
sys.path.insert(0,'.')
s=unittest.defaultTestLoader.loadTestsFromNames(['held','test_witness'])
r=unittest.TestResult()
s.run(r)
u=resource.getrusage(resource.RUSAGE_SELF)
print(json.dumps(dict(n=r.testsRun,issues=[str(t)for t,_ in r.errors+r.failures+r.skipped],detail=[msg[-350:]for t,msg in r.errors+r.failures],cpu=u.ru_utime+u.ru_stime,rss=u.ru_maxrss)))"""
def grade(key):
    pin=load(base/(key+'.pin.json'))
    with tempfile.TemporaryDirectory()as tmp:
        for p,sha in pin['files'].items():
            raw=(base/key/Path(p).name).read_bytes()
            assert digest(raw)==sha
            (Path(tmp)/Path(p).name).write_bytes(raw)
        (Path(tmp)/'held.py').write_bytes((base/'held/held.py').read_bytes())
        return json.loads(sp.check_output([sys.executable,'-I','-B','-c',run_tests],cwd=tmp))
if __name__=='__main__':
    out={k:grade(k)for k in ['one','two']}
    write(base/'grades.json',out)
    print(out)
