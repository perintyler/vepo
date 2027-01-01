from policy524 import *
from posterior518 import domain,Work
def main():
    w,u,a=Work(),Work(),Work()
    data=domain(w)
    try:
        forest,C,(R,G),total,shared=compile_all(data,w,u,a)
    finally:print(dict(w),dict(u),dict(a))
    internal=[z for z in forest.nodes if isinstance(z,tuple)]
    leaves=[z for z in forest.nodes if isinstance(z,bytes)]
    words=sum(map(len,leaves))
    edges=sum(len(y) for _,y in internal)
    programs=sum(len(r) for t,d,f,r in C)
    size=words+2*len(leaves)+3*len(internal)+2+3*edges+5*len(G)+2*(max(R)+1)+2*programs+3*len(C)
    print('shape',len(internal),len(leaves),words,edges,len(G),max(R),len(C),programs,size)
    print('costs',total,shared)
    assert (total,shared)==(25677753369316887552,25678331680329894912)
if __name__=='__main__':main()
