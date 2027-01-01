"""Cross-check concrete long choices, report triples and literal Vepo matches."""
from collections import Counter
from itertools import product
from pathlib import Path
import json
import os
import re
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
        compile_unit("TripleMenu")
    result=subprocess.run([lean,"--stdin"],input=source,text=True,capture_output=True,env=env)
    assert result.returncode==0,(result.stdout[-1000:],result.stderr)
    return result.stdout.splitlines()




def grep_fixture(root,lines):
    env={k:v for k,v in os.environ.items() if not k.startswith(("GIT_","VEPO_"))}
    env.update(GIT_AUTHOR_NAME="Test",GIT_COMMITTER_NAME="Test",
               GIT_AUTHOR_EMAIL="test@example.invalid",GIT_COMMITTER_EMAIL="test@example.invalid",
               GIT_CONFIG_NOSYSTEM="1",GIT_CONFIG_GLOBAL=os.devnull,
               GIT_AUTHOR_DATE="2020-01-01T00:00:00Z",GIT_COMMITTER_DATE="2020-01-01T00:00:00Z")
    def cmd(*args,code=0):
        r=subprocess.run(args,cwd=root,env=env,capture_output=True,text=True,timeout=30)
        assert r.returncode==code,(args,r.returncode,r.stderr,r.stdout[:100])
        return r.stdout.strip()
    cmd("git","init","-q","-b","main")

    src="\n".join(lines)+"\n"
    (root/"cases.txt").write_text(src)
    cmd("git","add","cases.txt")
    oid=cmd("git","commit-tree",cmd("git","write-tree"),"-m","three populations")
    cmd("git","update-ref","refs/heads/main",oid)
    cmd("vepo","init")
    cmd("vepo","new","sample")
    rev=json.loads(cmd("vepo","read","sample","cases.txt","--json"))["delta_id"]
    data=json.loads(cmd("vepo","read",rev,"cases.txt","--json"))
    assert data["delta_id"]==rev and data["content"]==src
    for key in sorted(set(lines)):
        found=[line.lstrip(" ") for line in cmd("vepo","grep",rev,key,"cases.txt","--max","200").splitlines()]
        wanted=["cases.txt:"+str(i)+": "+s for i,s in enumerate(lines,1) if s==key]
        assert found==wanted,(next(((x,y) for x,y in zip(found,wanted) if x!=y),None),len(found),len(wanted))
    assert not cmd("vepo","grep",rev,"11","cases.txt",code=1)
    print(cmd("vepo","--version"),oid,rev,"native lines",len(lines))

def run(where,build=True):
    src="""import TripleMenu
open Occupancy.Marginal.Stop.Many.Triple
#eval do
  for i in allCases do
    for w in sites i do
      IO.println (String.ofList (w.map (fun (b : Bool) => if b then '1' else '0')))
"""
    sites=execute(src,where,build)
    assert len(sites)==180 and all(len(w)==79 for w in sites)
    lines=[]
    records=[]
    scores=[]
    for i in range(3):
        words=["0"*j+w+"0"*(59-j) for j,w in enumerate(sites[60*i:60*(i+1)])]
        counts=Counter(words)
        assert len(counts)==18 and max(counts.values())==4
        assert sum(x*x for x in counts.values())==216
        records.append([(w,j,counts[w]) for j,w in enumerate(words)])
        scores.append(sum((60-counts[w])**240 for w in words))
        lines+=words
    assert len(set(lines))==18 and all(len(x)==138 for x in lines)
    assert [len(set(row)) for row in zip(*records)]==[1]*40+[3]*20
    assert all(5*x<3*y for x,y in zip(scores,scores[1:]))
    for k in (2,3):
        for n in (1,2):
            rows=[Counter(product(row,repeat=n)) for row in records[:k]]
            all_keys=set().union(*rows)
            best=sum(max(r[y] for r in rows) for y in all_keys)
            assert best==k*60**n-(k-1)*40**n
            assert (3*best>=2*k*60**n)==(k==2 or n==2)
    with tempfile.TemporaryDirectory(prefix="three-worlds-") as folder:
        grep_fixture(Path(folder),lines)
    print("matched common",40,"identifying",20,"one draw pairs, two draws triple")

if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="triple-") as folder:
        run(Path(folder))
