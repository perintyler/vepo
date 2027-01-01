from pathlib import Path
import json,subprocess,hashlib,sys
pins=['6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b','20e95f5c848fc0a6a76b78eba51c3ac53ff69f94','d6036f206787580a4b0f6d8548b43e1579589ecf','576b0422202e751e05e6706fedef85f3e2cd4a0bf59c0fbbbfffbd72b1d4dc4a']
def fetch(dest):
    dest.mkdir(exist_ok=True)
    calls=total=0
    result={}
    for ref in pins:
        paths=subprocess.check_output(['vepo','ls',ref,'crates']).decode().splitlines()
        calls+=1
        sources={}
        for path in sorted(p for p in paths if p.endswith('.rs')):
            assert path.startswith('crates/') and '..' not in path.split('/')
            assert calls < 900
            b=subprocess.check_output(['vepo','read',ref,path])
            calls+=1
            total+=len(b)
            assert total<=32*1024**2
            digest=hashlib.sha256(b).hexdigest()
            out=dest/digest
            if out.exists():
                assert out.read_bytes()==b
            else:
                out.write_bytes(b)
            sources[path]=digest
        result[ref]=sources
        print(ref,len(sources),calls,total,file=sys.stderr,flush=True)
    print(json.dumps(result,sort_keys=True,indent=1))
if __name__=='__main__':
    fetch(Path(sys.argv[1]))
