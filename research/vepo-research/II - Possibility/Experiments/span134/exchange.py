from span import *
def check(f,M,C,w):
    delta={j:f.cost(M)-f.cost(M^j) for j in bits(C)}
    for b in bits(M^C):
        top=max(f.cost(b|j)-f.cost(j) for j in bits(C))
        loss=f.cost(b)-w+sum(max(0,top-v) for v in delta.values())
        yield b.bit_length(),top,loss
if __name__=='__main__':
    for tag,f,M,p in series():
        C,w=f.old.most_common(1)[0]
        C&=M
        z=list(check(f,M,C,w))
        print(tag,w,len(z),max(row[2] for row in z),[row for row in z if row[2]>0])
