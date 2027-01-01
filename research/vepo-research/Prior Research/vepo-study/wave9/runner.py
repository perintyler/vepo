import sys,json,unittest,resource
sys.path.insert(0,'.')
def run(ids):
    if ids==["held_A"]:
        from A import compile_graph
        _, graph=compile_graph(4, [((0,1,2,3),1,1)], [])
        if [len(layer) for layer in graph]!=[2,4,4,4]:
            return dict(n=1,failures=["single OR prefix partition"],errors=[],skips=0,
                        details=["reject full-prefix expansion before wide case"])
    try:
        for name in ids:compile(open(name+".py","rb").read(),name,"exec")
    except SyntaxError as e:
        return dict(n=0,failures=[],errors=["syntax"],skips=0,details=[str(e)])
    suite=unittest.defaultTestLoader.loadTestsFromNames(ids)
    result=unittest.TestResult()
    suite.run(result)
    return dict(n=result.testsRun,failures=[str(test)for test,s in result.failures],errors=[str(test)for test,s in result.errors],skips=len(result.skipped),
                details=[m.splitlines()[-1][:160]for t,m in result.errors+result.failures])
out={k:run(ids)for k,ids in json.loads(sys.argv[1]).items()}
u=resource.getrusage(resource.RUSAGE_SELF)
print(json.dumps(dict(groups=out,cpu=u.ru_utime+u.ru_stime,rss=u.ru_maxrss)))
