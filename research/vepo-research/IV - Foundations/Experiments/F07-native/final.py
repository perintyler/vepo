"""Read-only access to the pinned Git object store. Every test ref is disposable."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
exe=hashlib.sha256(Path(shutil.which("vepo")).read_bytes()).hexdigest()
assert exe=="b617c102c754cc0fbef32deb6acfd5fa5ad96a3eb0ccc7239f01d3f78b4c66a6"
print("python",sys.version.split()[0],"vepo sha256",exe)
import subprocess
import tempfile

base="d6036f206787580a4b0f6d8548b43e1579589ecf"
path="vepo.toml"
head=Path.cwd()
assert (head/".git/objects").is_dir() and subprocess.check_output(["git","rev-parse","HEAD"]).decode().strip()==base
env=os.environ.copy()
for k in ["VEPO_DELTA","VEPO_TASK","VEPO_SLOT","VEPO_SLOT_DIR","VEPO_BASE_OID","VEPO_LEASE_SOCK","VEPO_PORT_OFFSET"]:
    env.pop(k,None)
assert not any(k in env for k in ["GIT_DIR","GIT_INDEX_FILE","GIT_WORK_TREE","GIT_COMMON_DIR"])
calls = 0
with tempfile.TemporaryDirectory(prefix="foundations-native-") as root:
    cwd=Path(root).resolve()
    assert ".vepo" not in cwd.parts and cwd!=head
    def cmd(*args,data=None):
        global calls
        calls+=1
        assert calls<100
        ret=subprocess.run(args,cwd=cwd,input=data,env=env,capture_output=True)
        if ret.returncode:
            print(args,ret.returncode,ret.stdout.decode(),ret.stderr.decode(),flush=True)
            raise RuntimeError(args)
        return ret.stdout.decode()
    def v(*args,data=None):
        return cmd("vepo","-C",str(cwd),*args,data=data)
    version=v("--version").strip()
    print(version,base)
    assert "2bb27f6, clean" in version
    cmd("git","init","-q","-b","fixture")
    assert Path(cmd("git","rev-parse","--show-toplevel").strip()).resolve()==cwd
    (cwd/".git/objects/info/alternates").write_text(str(head/".git/objects")+"\n")
    (cwd/".git/HEAD").write_text(base+"\n")
    original=cmd("git","show",base+":"+path)
    assert cmd("git","ls-tree",base,path).startswith("100644 blob ")
    changed=original+"\n# F07 boundary\n"
    v("init")
    assert (cwd/".vepo").exists()
    def read(ref):
        r=json.loads(v("read",ref,path,"--json"))
        assert re.fullmatch("[0-9a-f]{64}",r["delta_id"])
        assert r["path"]==path and r["executable"] is False
        return r["delta_id"],r["content"]
    def verify(ref):
        id_,content=read(ref)
        assert read(id_)==(id_,content) and content in (original,changed)
        print(ref,id_,int(content==changed),hashlib.sha256(content.encode()).hexdigest(),flush=True)
        assert int("# F07 boundary" in content)==int(content==changed)
        assert (len(content.encode())-len(original.encode()))==int(content==changed)*len("\n# F07 boundary\n")
        global calls
        calls+=1
        p=subprocess.run(["vepo","-C",str(cwd),"grep",id_,"F07 boundary",path],env=env,cwd=cwd,capture_output=True)
        assert p.returncode==int(content==original) and (b"F07 boundary" in p.stdout)==(content==changed), (p.stdout,p.stderr)
        return id_,int(content==changed)
    def edit(ref,old,new):
        id_,content=read(ref)
        assert content==old
        v("edit",ref,path,"--stdin","--expected-delta-id",id_,data=new.encode())
        return verify(ref)
    for ref in ("leftA","rightB"):
        v("new",ref,"--base",base,"--author",ref)
    a,aa=edit("leftA",original,changed)
    b,bb=edit("rightB",original,changed)
    assert a!=b
    v("fork",a,"revertC")
    c,cc=edit("revertC",changed,original)
    def compose(name,*args):
        v("compose",*args,"--as",name,"--fail-on-conflict")
        return verify(name)
    ac,acv=compose("ac",a,c)
    bc,bcv=compose("bc",b,c)
    ab,abv=compose("ab",a,b)
    _,lv=compose("leftexpr",ab,c)
    right,rv=compose("rightexpr",a,bc)
    _,fv=compose("flat",a,b,c)
    H=[[aa,acv],[bb,bcv]]
    print("table",H,"regrouped",lv,rv,"flat",fv,"commands",calls)
    assert H==[[1,0],[1,1]] and (lv,rv,fv,cc,abv)==(0,1,1,0,1)
    assert ac==c and right==bc and rv==bcv
    print("nonexecutable, exact path, byte delta and literal matched")
    for key,ref in [("C",c),("AB",ab),("BC",bc)]:
        print(key,v("log",ref,"--limit","6").strip())
    print("including HEAD check",calls+1)
