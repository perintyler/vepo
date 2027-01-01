from finish import *
import csv
folder=Path(sys.argv[1])
data=(folder/'input2').read_text().splitlines()
_,idx,_=json.loads((folder/'meta2').read_text())
n=int(data[0].split()[1])
masks=[0,0]
for row in data[1:n-1]:
    j,a,b=map(int,row.split())
    masks.append(masks[a]|masks[b]|1<<j)
assert len(masks)==n
index=dict(idx)
shell={i:masks[index[i]] if i in index else 1<<(80+i) for i in range(1,77)}
dep=Counter()
for row in list(csv.reader(open('pairs.csv')))[1:]:
    i,j,v,t,a,b=map(int,row)
    overlap=bool(shell[i]&shell[j])
    assert (v*t<a*(t-b))==overlap
    dep[overlap]+=1
print('overlap',dep,'support lengths',sorted(Counter(v.bit_count() for v in shell.values()).items()))
