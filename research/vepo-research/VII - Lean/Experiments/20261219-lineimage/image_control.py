"""Compare the verified relative price list with independent BFS and direct subsequences."""
from pathlib import Path
import os
import re
import json
import tempfile
import subprocess
from alignment_control import search
from extreme_control import dist

def execute(source,where,build=True):
    lean=Path.home()/"repos/vepo-research/VII - Lean/lean"
    env=dict(os.environ,LEAN_PATH=str(where))
    if build:
        proof=Path(__file__).resolve().parent/"Proofs"
        done={"Std"}
        def compile_unit(name):
            if name in done:
                return
            p=proof/(name+".lean")
            for dep in re.findall(r"^import (\w+)$",p.read_text(),re.M):
                compile_unit(dep)
            subprocess.run([lean,"-R",proof,"-o",where/(name+".olean"),p],
                           env=env,check=True,stdout=subprocess.DEVNULL)
            done.add(name)
        compile_unit("RecordPriceImage")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def run(where,build=True):
    _,_,forms=search()
    src="""import RecordPriceImage
open CutModel.Alignment
#eval do
  for p in codes.map encode do
    IO.println [p.1,p.2.1,p.2.2]
"""
    seen=[tuple(json.loads(s)) for s in execute(src,where,build)]
    assert len(seen)==68 and set(seen)==set(forms)
    assert max(len(forms[v]) for v in seen)==8
    def read(t,words):
        d=[dist(t,u) for u in words]
        return tuple(y-d[0] for y in d[1:])
    base=["AGB","AGDMM","CMMGB","CMMGDMM"]
    for v,t in forms.items():
        assert read(t,base)==v
    changed=["AGB","AGDNN","CMMGB","CMMGDNN"]
    cases=[("ADNN",changed),("CMMB",changed)]
    for t,w in cases:
        v=read(t,w)
        assert v not in seen and v in [(-4,4,0),(4,-4,0)]
        print("marker change",t,v)
    print("all 68 relative tables matched")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="record-image-") as folder:
        run(Path(folder))
