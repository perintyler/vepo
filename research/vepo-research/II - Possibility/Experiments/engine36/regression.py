import sys,json
from pathlib import Path
from balanced import balanced
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'joint31'))
from topology import instances
from real import value
rows=[]
for name in ['final','extra']:
    rows+=json.loads((root/'cyclic35'/(name+'.json')).read_bytes())
for tag,f,g,off in instances():
    for z,pct,t,count,w in rows:
        if z!=tag: continue
        try:
            menu=balanced(g,f,t,off=off)
            assert menu.count==count
            j=count//3
            x=menu.decode(j)
            assert menu.encode(x)==j and menu.decode(count-1-j)==x^menu.low^menu.high
            assert not x&off and value(x,g)>=t
            print(z,pct,len(menu.controls),count.bit_length()-1,'equal endpoints',list(w)==[menu.low,menu.high],value(x,g))
        except OverflowError as ex: print('capped',tag,pct,ex)
