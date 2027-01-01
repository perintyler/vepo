"""Reconstitute the first pinned test input of joint1/observer.py, no checkout."""
import hashlib,zlib
def restore(root):
    def load(kind,b):
        content=(kind+' '+str(len(b))).encode()+b'\0'+b
        oid=hashlib.sha1(content).hexdigest()
        path=root/'.git'/'objects'/oid[:2]/oid[2:]
        path.parent.mkdir(exist_ok=True)
        with path.open('xb') as out:out.write(zlib.compress(content))
        return bytes.fromhex(oid)
    a=load('blob',b'fn broken(\n')
    b=load('blob',b'fn same() {}\n')
    tree=load('tree',b'100644 a.rs\0'+a+b'100755 b.rs\0'+b)
    who=b'Test <test@example.invalid> 946684800 +0000'
    return load('commit',b'tree '+tree.hex().encode()+b'\nauthor '+who+b'\ncommitter '+who+b'\n\ntyped\n').hex()
