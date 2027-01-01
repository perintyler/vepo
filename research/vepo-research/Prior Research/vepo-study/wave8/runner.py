import sys,json,unittest,resource
sys.path.insert(0,'.')
def run(ids):
    suite=unittest.defaultTestLoader.loadTestsFromNames(ids)
    result=unittest.TestResult()
    suite.run(result)
    return dict(n=result.testsRun,failures=[str(test)for test,s in result.failures],errors=[str(test)for test,s in result.errors],skips=len(result.skipped),
                details=[m.splitlines()[-1][:160]for t,m in result.errors+result.failures])
out={k:run(ids)for k,ids in json.loads(sys.argv[1]).items()}
u=resource.getrusage(resource.RUSAGE_SELF)
print(json.dumps(dict(groups=out,cpu=u.ru_utime+u.ru_stime,rss=u.ru_maxrss)))
