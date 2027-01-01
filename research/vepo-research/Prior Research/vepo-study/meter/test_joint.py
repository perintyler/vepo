import json,sys,runpy
from pathlib import Path
r=Path(__file__).resolve().parent
sys.path.insert(0,str(r/'joint'))
from frontier import layers
from decisions import evaluate
from transfer.check import factors as example
from frozen import small_cases,wide_cases
class Table(str):
    calls=0
    def __getitem__(self,key):
        type(self).calls+=1
        return super().__getitem__(key)
def access(work):
    Table.calls=0
    value=work()
    return value, Table.calls
def comparison():
    independent=[[runpy.run_path(str(folder/(x+'.py')))['solve'] for x in 'ABCD']for folder in [r/'selected',r/'shared/selected']]
    references=json.loads((r/'transfer/result.json').read_text())
    measurements=[]
    for copies in (1,16):
        n=8*copies
        f=[(s,Table(t))for s,t in example(copies)]
        w=[3,-2,5,0,4,-6,2,1] if copies==1 else [(i%7)-3 for i in range(n)]
        origin=sum(0b10110110<<(8*j) for j in range(copies))
        args=n,f,w,origin
        a,c0=access(lambda:tuple(fn(*args) for fn in independent[0]))
        b,c1=access(lambda:tuple(fn(*args) for fn in independent[1]))
        compiled,c2=access(lambda:layers(n,f))
        c,reads=access(lambda:evaluate(compiled,w,origin))
        assert a==b==c and reads==0 and c2<c0 and c2*4==c1
        if copies==16:assert c.counts==tuple(map(int,references['wide']['counts']))
        measurements.append(dict(n=n,standalone=c0,independent_graphs=c1,joint=c2,edges=sum(map(len,compiled[1])),counts=a[0]))
    return measurements
if __name__=='__main__':
    report={}
    for k,gen in [('small',small_cases),('wide',wide_cases)]:
        cases=gen()
        for (n,f,w,x),expected in cases:
            assert evaluate(layers(n,f),w,x)==expected
        report[k]=len(cases)
    report['transfer']=comparison()
    print(json.dumps(report,indent=2))
