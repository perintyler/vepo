"""Exploratory cross-product of implementations and independent test alternatives."""
from integrate import *
import shutil,tempfile,itertools
runner="""
import json, resource, unittest
result={}
for i in range(4):
    suite=unittest.defaultTestLoader.loadTestsFromName('test'+str(i))
    r=unittest.TestResult()
    suite.run(r)
    result[i]=[r.testsRun,[t._testMethodName for t,_ in r.errors+r.failures+r.skipped]]
u=resource.getrusage(resource.RUSAGE_SELF)
print(json.dumps([result,[u.ru_utime+u.ru_stime,u.ru_maxrss]]))
"""
def cross():
    data={}
    usage=[]
    for c in 'ABCD':
        rows=[]
        for team in teams:
            with tempfile.TemporaryDirectory() as tmp:
                d=Path(tmp)
                shutil.copy(base/'submissions'/who(team,c)/(c+'.py'),d)
                for i,k in enumerate(teams):
                    shutil.copy(base/'submissions'/who(k,c)/('test_'+c+'.py'),d/f'test{i}.py')
                out,resources=json.loads(sp.check_output([sys.executable,'-I','-B','-c','import sys;sys.path.insert(0,".")\n'+runner],cwd=d))
                usage.append(resources)
                rows.append([out[str(i)]for i in range(4)])
        data[c]=rows
    return data,usage
def analyze(data):
    summary={}
    grades=read('grades')
    for c,rows in data.items():
        for i,t in enumerate(teams):
            g=grades[t][0]['test_'+c]
            assert rows[i][i][0]==g['n'] and bool(rows[i][i][1])==bool(g['bad'])
        masks=[sum(1<<i for i,(n,bad) in enumerate(row) if n and not bad)for row in rows]
        choices=[]
        for m in range(1,16):
            codes=[t for t,a in zip(teams,masks)if a&m==m]
            tests=[t for i,t in enumerate(teams)if m>>i&1]
            if codes:choices.append((len(codes)*len(tests),codes,tests))
        best=max(x[0]for x in choices)
        summary[c]=dict(matrix=[''.join('+'if m>>i&1 else '-'for i in range(4))for m in masks],
                        rectangles=[list(v)for v in choices if v[0]==best],
                        pairs=sum(m.bit_count()for m in masks))
    return summary
if __name__=='__main__':
    data,usage=cross();report=analyze(data)
    save('cross',dict(data=data,usage=usage,summary=report))
    print(teams,report,sum(x for x,y in usage),max(y for x,y in usage))
