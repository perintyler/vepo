from rankcuts import *
from fast import *
from rankcuts import data as recent
def corpus():
    for tag,r in recent.items():
        yield tag,Data(r['graph']),31 if tag=='222' else r['peel']['plan']['upper']
    for tag in cases:
        f,_,L=get(tag)
        yield tag,f,L
def select(f):
    return max(bits(f.U),key=lambda j:(min(f.cost(j),f.cost(f.U^j)),-j))
if __name__=='__main__':
    for tag,f,L in corpus():
        b=select(f)
        print(tag,f.n,L,b.bit_length(),min(f.cost(b),f.cost(f.U^b)),[j.bit_length() for j in bits(f.U) if min(f.cost(j),f.cost(f.U^j))>=L])
