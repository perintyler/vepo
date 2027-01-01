from pathlib import Path
root=Path(__file__).parent
s=(root.parent/'229-localplan'/'panel.py').read_text()
s='from functools import partial\nfrom watch import Watch\nfrom localplan import Team\nfrom fractions import Fraction\n'+s
s=s.replace("actors=network(d,teams,range(n),edges)", "actors=network(d,teams,range(n),edges,partial(Watch,rng=Random(230)))")
s=s.replace("if actor.ready(j):ready.add(j)", "assert actor.ready(j)==Team.ready(actor,j)\n                if actor.ready(j):ready.add(j)")
s=s.replace("        print(k,p,", """        inc=sum(a.incidences for a in actors.values())
        assert inc==sum(a.inspected for a in actors.values())
        harm=sum((Fraction(1,i+1) for a in actors.values() for j,m in a.blocks.items()
                  for i in range(m.bit_count()+len(a.inbox[j]))),Fraction(0))
        print('watch',k,p,inc,sum(a.wakes for a in actors.values()),round(float(harm),3),flush=True)
        print(k,p,""")
(root/'panel.py').write_text(s)
s=(root.parent/'229-localplan'/'oracle.py').read_text()
s='from watch import Watch\nfrom functools import partial\nfrom random import Random\n'+s
s=s.replace("network(d,t,range(n),x)","network(d,t,range(n),x,partial(Watch,rng=Random(230)))")
s=s.replace("if not a.ready(j):continue","assert a.ready(j)==(a.approved(j) and all(i in seq for i,v in x if v==j))\n            if not a.ready(j):continue")
with (root/'oracle.py').open('a') as f:f.write(s)
