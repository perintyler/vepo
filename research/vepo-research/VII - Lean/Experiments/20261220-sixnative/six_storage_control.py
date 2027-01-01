"""Read back the entire witness on an isolated disposable Vepo fork."""
from itertools import product
from pathlib import Path
import os
import re
import json
import subprocess
import tempfile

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
        compile_unit("SmallMinimum")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()





from itertools import combinations
from functools import lru_cache



from adaptive_spectrum_control import ready,optima
from reward_pin_control import branches
from leaf_route_control import PRE

OPEN=PRE+"""
open CutModel.Alignment.Residual.PairwiseCost.Adaptive.Guarded
open CutModel.Alignment.Residual.PairwiseCost.Adaptive.SmallConflict
"""

from adaptive_five_control import native
from six_file_control import collect,lcs


def run(where,build=True):
    words,costs=collect(where,build)
    stored=native(words)
    assert stored==words
    target=stored["target"]
    def prices(target):
        return [61+len(target)-2*lcs(stored[f"case-{i}"],target) for i in range(64)]
    assert prices(target)==costs
    assert all(a!=b for a,b in zip(prices(target[:-1]),costs,strict=True))
    print("65 LF files verified, shortened target changes all 64 distances")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="six-storage-") as folder:
        run(Path(folder))
