"""Count class signatures and contrast a matching key outside its population."""
from panel_controls import execute
from suite_batch_control import subsets


pre="""def panelText (ids : Word) (pop : List Edges) : String :=
  let ts := Panel.select ids pop
  toString (ts.length, pop.map (fun g => (key ts g).map Bool.toNat))
"""


def read(line):
    from ast import literal_eval
    count,keys=literal_eval(line)
    assert count<=max(0,len(set(map(tuple,keys)))-1)
    assert all(len(k)==count for k in keys)
    return count,keys


def run(where,build=False):
    gs=subsets([(1,0),(2,0),(2,1)])
    src=pre+"""#eval do
  for i in List.range 6 do
    IO.println (panelText [0,1] (family i))
#eval IO.println (panelText [] [])
"""
    for pop in [gs,gs[::-1],gs+gs]:
        src+=f"#eval IO.println (panelText [1,2] {pop})\n"
    src+="""#eval do
  let ts := Panel.select [0,1] (family 1)
  IO.println (key ts (fork 9)==key ts [])
"""
    out=execute(where,src)
    assert len(out)==11 and out[-1]=="true"
    for i in range(6):
        n,keys=read(out[i])
        assert n==i and len(set(map(tuple,keys)))==i+1
    assert read(out[6])==(0,[])
    a,b,c=[read(t)[1] for t in out[7:10]]
    assert c==a+a and len(a)==8
    assert all((a[i]==a[j])==(b[7-i]==b[7-j]) for i in range(8) for j in range(8))
    print(out)
