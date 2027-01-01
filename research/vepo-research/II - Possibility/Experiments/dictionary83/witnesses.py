from curves import *
import itertools
def count(scope,seq):
    return len({tuple(next(j for j,m in enumerate(r) if m>>x&1) for r,x in zip(scope,z)) for z in seq})
def U():
    _,hi,*_=json.loads(Path('1.json').read_text())
    for cap in (84,56):
        main=next(z for z,w in hi if size(z)==cap)
        seq=[]
        for i,j,k,l in itertools.product(*[range(len(main[m])) for m in [5,7,8,14]]):
            n=j+2*k
            row=[0]*16
            row[5]=([2,[1,3,4][n%3],5] if cap==84 else [[2]*12+[1 if l else 3,4],5])[i]
            if type(row[5])==list:row[5]=row[5][n]
            row[7]=[1,0][j]
            row[8]=k
            row[14]=2*l
            row[6]=n%4
            row[10]=[1,4,5][(n//4)%3]
            row[11]=[2,3,4,5,0,9][k%6]
            for col in [0,1,2,3,4,9,12,15]:
                row[col]=len(seq)%sum(main[col]).bit_count()
            seq.append(row)
        fail=[(size(t),w,count(t,seq)) for t,w in hi if count(t,seq)<size(t)]
        print('U',cap,fail)
        Path(str(cap)+'seq.json').write_text(json.dumps(seq))
U()
