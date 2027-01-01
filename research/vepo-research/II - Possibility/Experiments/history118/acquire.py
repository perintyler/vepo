from pathlib import Path
import json,subprocess,hashlib,sys
pins=Path(__file__).with_name('pins.txt').read_text().splitlines()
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
            assert calls < 1400
            b=subprocess.check_output(['vepo','read',ref,path])
            calls+=1
            total+=len(b)
            assert total<=48*1024**2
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
