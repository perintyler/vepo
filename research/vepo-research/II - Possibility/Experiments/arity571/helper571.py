from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import os,tarfile,subprocess,re,json
from trace_model import PACKAGES
from migration_check import require
from order_blocks import Work
from collections import Counter,defaultdict
from rust_screen import endpoint
from attachment_check import modules
from affine_sweep import bits

def read_inventory(inputs,w):
    with TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
        root = Path(tmp)
        for package, digest in PACKAGES.items():
            archive, = Path.home().glob(f".cargo/registry/cache/*/{package}.crate")
            require(sha256(archive.read_bytes()).hexdigest() == digest)
            with tarfile.open(archive) as tar:
                tar.extractall(root, filter="data")
        tree, rust = (root / name for name in PACKAGES)
        reader = root / "cuts"
        subprocess.run(["cc", "-O0", "-UNDEBUG", "-I", tree / "include", "-I", tree / "src",
                        "-I", rust / "src", Path(__file__).with_name("calls571.c"),
                        tree / "src/lib.c", rust / "src/parser.c", rust / "src/scanner.c",
                        "-o", reader], check=True)

        result=[]
        for off in range(0,len(inputs),250):
            paths=[]
            for i,b in enumerate(inputs[off:off+250]):
                w.charge('parse_bytes',len(b))
                assert b
                paths.append(root/str(i))
                paths[-1].write_bytes(b)
            out=subprocess.check_output([reader,*paths],text=True)
            for row in out.splitlines():
                w.charge('rows',1,400000)
                if row.startswith('file '):
                    _,j,err=row.split()
                    assert len(result)==int(j)+off
                    w['flags']+=int(err)
                    result.append([])
                else:
                    kind,lo,hi,n=row.split()
                    buf=inputs[len(result)-1][int(lo):int(hi)]
                    if not re.fullmatch(rb'(?:r#)?[A-Za-z_]\w*(?:::(?:r#)?[A-Za-z_]\w*)*',buf):
                        w['skip']+=1
                        continue
                    path=tuple(q.removeprefix('r#') for q in buf.decode().split('::'))
                    result[-1].append((kind,path,int(n)))
        assert len(result)==len(inputs)
        return result
