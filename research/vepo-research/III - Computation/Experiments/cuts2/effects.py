"""Execute an offline certificate against a fallible ordered observer."""
from cuts import Trial
from itertools import product
import json
ORDER=((0,),(1,4,0),(2,1),(3,2,4),(3,))
SIZES=(3,2,2,3,1)
SITES=[(i,j) for i,row in enumerate(ORDER) for j in range(len(row))]
def execute(schedule, keep):
    log=[]
    reads=[]
    retained={}
    calls=hits=0
    for i,row in enumerate(ORDER):
        result=[]
        for j,x in enumerate(row):
            reads.append((i,j,x))
            event=schedule.get((i,j),'ok')
            if event in ('missing','denied'):
                result=['unavailable',j,x,event]
                break
            actual=('alternate' if event=='tool' else 'base',bytes([x])*SIZES[x])
            if event=='edit': actual=(actual[0],b'!'*SIZES[x])
            if x in retained and retained[x][0]==actual:
                hits+=1
                diagnostic=retained[x][1]
            else:
                calls+=1
                diagnostic=(actual[0],list(actual[1]),actual[1][0]%2)
            result.append((j,x,diagnostic))
            if keep is not None:
                # Capacity is enforced even after changed paths and skipped events.
                retained[x]=(actual,diagnostic)
                allowed=keep[SITES.index((i,j))]
                retained={y:v for y,v in retained.items() if allowed>>y&1}
                assert len(retained)<=2 and sum(SIZES[y] for y in retained)<=3
        log.append((i,result))
    return json.dumps(log).encode(),reads,calls,hits

trial=Trial(SIZES,(1,)*5,2,3)
trial.solve(ORDER)
total=0
events=('ok','missing','denied','edit','tool')
for changes in product(events,repeat=4):
    schedule=dict(zip(((1,0),(1,2),(2,1),(3,2)),changes))
    reference=execute(schedule,None)
    actual=execute(schedule,trial.certificate)
    assert reference[:2]==actual[:2] and actual[2]+actual[3]==reference[2]
    if changes==('ok',)*4: assert actual[3]==2
    total+=1
print(total,'ordered response tapes matched. Clean tape saves two of ten evaluations.')
