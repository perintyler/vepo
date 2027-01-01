"""Compare the classification against a fixed family of concrete depth-zero probes."""
from historyviewuniversal_tags_control import intro,keys3,execute,literal_eval,product
from historyviewbundle_fixed_control import subsets


def run(where,build=False):
    caps=[[0,4,1,1,1],[1,2,1,2,3],[2,3,1,1,1],[3,4,1,1,1]]
    ls=subsets(3)
    code=intro+f"""def k3s : List (List Nat) := {keys3}
def caps3 : List (List Nat) := {caps}
def subsets3 : List (List Nat) := {ls}
def runPair (k c : List Nat) (t : List (Event Nat Unit)) ts us :=
  let f := getNat k
  let h := capacity c
  [(ViewInterval.accepts (t::ts) us f t h 0).toNat,(ViewFirst.testAny (t::ts) us f t h).toNat]
#eval do
  for k in k3s do
    for c in caps3 do
      for a in [:3] do
        for i in [:3] do
          for j in [:3] do
            IO.println (runPair k c (path Unit a i) [] [path Unit a j])
      for l in subsets3 do
        let w := requests Unit false l
        IO.println (runPair k c w [] (l.map fun a => w++[ask Unit a]))
        for (i,j) in [(0,1),(0,2),(1,2)] do
          IO.println (runPair k c (coded i j l i) (l.map (coded i j l))
            (l.map fun a => coded i j l a++[ask Unit a]))
"""
    rows=iter(map(literal_eval,execute(where,code)))
    required=[{a} for a in range(3) for _ in range(9)]+[set(l) for l in ls for _ in range(4)]
    configs=list(product(keys3,caps))
    results=[[next(rows) for _ in required] for _ in configs]
    assert next(rows,None) is None
    def fits(k,c,l):
        need={k[i] for i in l}
        return len(need)<=c[0] and sum(c[2+j] for j in need)<=c[1]
    def rule(f,c,g,d,t):
        live=[x for x in t if fits(f,c,[x])]
        if not live:
            return True
        if any(f[i]==f[j] and g[i]!=g[j] for i,j in product(range(3),repeat=2)):
            return False
        if f!=g:
            return fits(g,d,live)
        return all(not fits(f,c,l) or fits(g,d,l) for l in ls if set(l)<=set(t))
    count=0
    for r,(f,c) in enumerate(configs):
        for s,(g,d) in enumerate(configs):
            for t in ls:
                passes=all(not x[0] or y[1] for x,y,m in zip(results[r],results[s],required)
                           if m<=set(t))
                assert passes==rule(f,c,g,d,t)
                count+=1
    print(count,"map, capacity and eligibility choices on the three-input domain")
