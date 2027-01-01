from residual import *
import residual
def three():
    full=255
    for z in (2,):
        for idx in [(0,2,2,0)]:
            if not canon(idx):continue
            L=[(put(E,0,j//2),put(E,0 if j<2 else z,j%2),put(E,idx[j],b)) for j in range(4) for b in (0,1)]
            good=[]
            for s in range(1,256):
                if s&(s>>1)&85 or s.bit_count()>3:continue
                if ok((E,)*3,tuple(h for i,h in enumerate(L) if s>>i&1),9):good.append(s)
            print("largest", [s for s in good if s.bit_count()==3])
            for s in good:
                if s.bit_count()<3:continue
                for t in good:
                    if not s&t and 255-s-t in good:
                        print('found',z,idx,s,t,255-s-t)
                        return
    print('none')
three()
print('units',solve.steps+residual.steps)
