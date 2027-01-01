import unittest,json,resource
out={}
for c in 'ABCD':
 for kind in ('held_','test_'):
    key=kind+c
    tests=unittest.defaultTestLoader.loadTestsFromName(key)
    r=unittest.TestResult()
    tests.run(r)
    out[key]=dict(n=r.testsRun,bad=[str(t)[:140] for t,_ in r.errors+r.failures+r.skipped][:6],details=[s.splitlines()[-1][:180]for _,s in r.errors+r.failures][:6])
u=resource.getrusage(resource.RUSAGE_SELF)
print(json.dumps([out,dict(cpu=u.ru_utime+u.ru_stime,rss=u.ru_maxrss)]))
