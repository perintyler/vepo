from freq541 import frequencies
from byte_median import CUT,Attached,REFS,read_snapshot,variants,fingerprint
from source_ordinal import digest
from preference_cores import soft,discover,certify,satisfies,address
from attached_inverse import observe,lift
from attached_rules import TRUE
from order_blocks import Work
from trace_model import PACKAGES
from migration_check import require
from tempfile import TemporaryDirectory
from pathlib import Path
from hashlib import sha256
from collections import Counter,defaultdict
from itertools import combinations
import os,re,tarfile,subprocess,json

type_kinds={'struct_item','union_item','enum_item','trait_item','type_item','mod_item'}
value_kinds={'function_item','const_item','static_item'}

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
                        "-I", rust / "src", Path(__file__).with_name("imports.c"),
                        tree / "src/lib.c", rust / "src/parser.c", rust / "src/scanner.c",
                        "-o", reader], check=True)
        paths = []
        result=[]
        uses=[]
        for off in range(0,len(inputs),300):
            paths=[]
            for i,b in enumerate(inputs[off:off+300]):
                w.charge('parse_bytes',len(b))
                assert b
                paths.append(root/str(i))
                paths[-1].write_bytes(b)
            out=subprocess.check_output([reader,*paths],text=True)
            for line in out.splitlines():
                w.charge('rows',1,400000)
                if line.startswith('file '):
                    _,j,error=line.split()
                    assert int(j)+off==len(result)
                    w['flags']+=int(error)
                    result.append([])
                    uses.append([])
                elif line.startswith("use "):
                    _,lo,hi,err=line.split()
                    if err!="0":w["bad_use"]+=1;continue
                    uses[-1].append(inputs[len(result)-1][int(lo):int(hi)])
                else:
                    _,kind,lo,hi,start,end,err=line.split()
                    if err!='0':
                        w['bad_items']+=1
                        continue
                    if kind not in type_kinds|value_kinds:
                        w['other']+=1
                        continue
                    name=inputs[len(result)-1][int(lo):int(hi)].removeprefix(b'r#')
                    if name==b'_' or not re.fullmatch(rb'[a-zA-Z_]\w*',name):
                        w['omit']+=1
                        continue
                    ns='type' if kind in type_kinds else 'value'
                    result[-1].append((ns,name.decode(),kind,int(start),int(end)))
        assert len(result)==len(inputs)
        return list(zip(result,uses,strict=True))


