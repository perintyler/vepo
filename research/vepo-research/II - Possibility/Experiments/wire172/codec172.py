from ctypes import CDLL,c_void_p,c_size_t,c_int,c_uint,c_ulonglong,create_string_buffer
from struct import pack
lib=CDLL('/opt/homebrew/lib/libzstd.dylib')
def fn(n,r,*a):
    f=getattr(lib,'ZSTD_'+n)
    f.restype=r
    f.argtypes=a
    return f
P,S=c_void_p,c_size_t
version=fn('versionNumber',c_uint)
assert version()==10507
compress=fn('compress_usingDict',S,P,P,S,P,S,P,S,c_int)
decompress=fn('decompress_usingDict',S,P,P,S,P,S,P,S)
bound=fn('compressBound',S,S)
size=fn('getFrameContentSize',c_ulonglong,P,S)
error=fn('isError',c_uint,S)
def encode(w,raw,d=b''):
    w.charge('frames',1,1200)
    w.charge('input',len(raw)+len(d),192*1024**2)
    c=fn('createCCtx',P)()
    assert c
    try:
        dst=create_string_buffer(bound(len(raw)))
        n=compress(c,dst,len(dst),raw,len(raw),d,len(d),9)
        assert not error(n)
        return dst.raw[:n]
    finally:assert fn('freeCCtx',S,P)(c)==0
def decode(buf,d=b''):
    n=size(buf,len(buf))
    assert n<=32*1024**2
    c=fn('createDCtx',P)()
    assert c
    try:
        out=create_string_buffer(n)
        k=decompress(c,out,n,buf,len(buf),d,len(d))
        assert not error(k) and k==n
        return out.raw[:k]
    finally:assert fn('freeDCtx',S,P)(c)==0
def frame(buf):
    return pack('>I',len(buf))+buf
def take(buf,i):
    assert i+4<=len(buf)
    n=int.from_bytes(buf[i:i+4])
    assert i+4+n<=len(buf)
    return buf[i+4:i+4+n],i+4+n
def stream(files):
    return b''.join(frame(p.encode())+frame(v) for p,v in sorted(files.items()) if v)
def unpack(buf):
    out={}
    i=0
    while i<len(buf):
        path,i=take(buf,i)
        data,i=take(buf,i)
        out[path.decode()]=data
    return out
def blob(w,raw,donors):
    return min((frame(bytes([j])+encode(w,raw,d)) for j,d in enumerate(donors)),key=len)
def recover(chunk,donors):
    return decode(chunk[1:],donors[chunk[0]])
