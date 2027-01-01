import unittest,sys,json,resource
existing=dict(P=['test_proc_sampler.'+c for c in ('ParseTest','TrackerTest','SamplerTest')],
              B=['test_bench_guard.JudgeTest'],R=['test_replay_trace'],Q=['test_queue_bench'])
def run(ids):
    suite=unittest.defaultTestLoader.loadTestsFromNames(ids)
    result=unittest.TestResult()
    suite.run(result)
    return dict(n=result.testsRun,failed=[str(t) for t,_ in result.failures],
        errors=[str(t) for t,_ in result.errors],skipped=len(result.skipped),
        details=[message.splitlines()[-1][:200]for _,message in result.failures+result.errors])
if __name__=='__main__':
    out={}
    for l in 'PQRB':
        if sys.argv[1]!='oldtests':out['held'+l]=run(['held_'+l])
        if sys.argv[1] in ('original','team'):out['base'+l]=run(existing[l])
        if sys.argv[1]!='original':out['new'+l]=run(['test_evidence_'+l])
    if sys.argv[1]!='oldtests':out['cross']=run(['cross'])
    u=resource.getrusage(resource.RUSAGE_SELF)
    print(json.dumps([out,dict(cpu=u.ru_utime+u.ru_stime,maxrss=u.ru_maxrss)]))
