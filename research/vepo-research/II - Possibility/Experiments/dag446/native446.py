from dag446 import *
from tempfile import TemporaryDirectory
from hashlib import sha256
import subprocess,ctypes

def emit(g,ports):
    P=[]
    E=[]
    R=[]
    I=[]
    for i,edges in [(0,[]),(0,[]),*g.nodes[2:]]:
        P.append((len(E)<<8)|i)
        E.extend((q<<8)|b for b,q in edges)
    P.append(len(E)<<8)
    high=max(n for k,n in ports)
    for n in range(high+1):
        I.append(len(R)//3)
        for k,t in sorted(ports):
            if t==n:R.extend([k,*ports[k,t]])
    I.append(len(R)//3)
    code="#include <stdint.h>\n#include <stddef.h>\n"
    for name,row in zip("peri",[P,E,R,I]):
        assert max(row)<2**32
        code+="static const uint32_t "+name+"[]={"+",\n".join(",".join(map(str,row[j:j+24])) for j in range(0,len(row),24))+"};\n"
    code+="""
int classify(uint32_t k,uint32_t bit,const unsigned char *s,size_t n){
    if(k>642 || bit>1 || (!s && n))return -1;
    if(n>sizeof(i)/sizeof(i[0])-2)return 0;
    uint32_t lo=i[n],hi=i[n+1];
    if(lo==hi)return 0;
    while(lo+1<hi){
        uint32_t m=(lo+hi)/2;
        if(r[3*m]<=k)lo=m;
        else hi=m;
    }
    uint32_t q=r[3*lo+1+bit], count=0;
    while(q>1){
        uint32_t a=p[q],stop=p[q+1]>>8;
        unsigned char b=s[a&255];
        count++;
        q=0;
        for(uint32_t j=a>>8;j<stop;++j)
            if((e[j]&255)==b){q=e[j]>>8;break;}
    }
    return (int)(count*2+q);
}
"""
    print("data bytes",4*sum(map(len,[P,E,R,I])),"source",len(code),sha256(code.encode()).hexdigest())
    return code
def native(ts,x,spec,g,ports):
    text=emit(g,ports)
    with TemporaryDirectory() as tmp:
        src=Path(tmp)/"program.c"
        lib=Path(tmp)/"index.dylib"
        src.write_text(text)
        subprocess.run(["cc","-std=c11","-Wall","-Wextra","-Werror","-O0","-dynamiclib",src,"-o",lib],check=True)
        f=ctypes.CDLL(str(lib)).classify
        f.argtypes=[ctypes.c_uint32,ctypes.c_uint32,ctypes.c_char_p,ctypes.c_size_t]
        f.restype=ctypes.c_int
        tests=0
        stop={}
        for k,n,d,options in reversed(spec):
            final=stop.get(n,len(x))
            stop[n]=k-1
            t=ts[n]
            for bit,root in enumerate(ports[k,n]):
                for s in t.words+[b"\x00"*n,b"\xff"*n]:
                    ok,c=g.test(root,s)
                    assert ok==bool(t.bits.get(s,0)&d)
                    for step in [k,final]:
                        assert f(step,bit,s,n)==2*c+ok
                        tests+=1
        assert f(0,0,None,0)==f(642,1,b"x"*255,255)==0
        assert f(643,0,None,0)==f(0,2,None,0)==-1
        print("native",tests)
def main():
    ts,order,L=load()
    x=get("joint438")
    assert sorted(order)==sorted(x)
    for t in ts.values():prepare(t)
    spec=list(designs(ts,x,L))
    g,ports,scores=compile_dag(ts,spec,False)
    native(ts,x,spec,g,ports)
if __name__=="__main__":main()
