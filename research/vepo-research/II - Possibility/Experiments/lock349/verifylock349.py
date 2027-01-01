from verify349 import *
from pathlib import Path
r={a:(V,C)for a,b,V,C,*_ in records()}
for row in (Path(__file__).parent/'main.log').read_text().splitlines():
    if row.startswith('window'):a=int(row.split()[1])
    elif row.startswith('models'):
        V,C=r[a]
        states=[]
        for text in row.split()[1:]:
            mask=int(text,16)
            state={v for v in range(1,len(V)+1)if mask>>v&1}
            assert sum(1<<v for v in state)==mask
            states.append(state)
        k,group=verify(V,C,*states)
        print(a,k,len(states[0]^states[1]),sorted({V[i-1]for i in group}))
        assert k=={32:2,16:2,8:5}[a]
