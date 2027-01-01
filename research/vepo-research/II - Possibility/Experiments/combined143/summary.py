from test_portfolio import compare
from collections import Counter
from pathlib import Path
import json
E=Path(__file__).parent
def read(k):return json.loads((E/(k+".json")).read_bytes())
out,checked=map(read,["cached","checked"])
assert read("real")=={"126":out["126"]} and read("verified")=={"126":checked["126"]}
print("tiny",compare())
baseline={'021':(2317,161967),'402':(1326,27733),'513':(1142,24630),'604':(1259,39138),'615':(1155,33302),'120':(574,1903),'144':(422,3242),'168':(206,493),'192':(73,504),'216':(27,242),'240':(73,581)}
for t,v in read("../transfer139/results").items():baseline[t]=v['insertion']['peak'],v['insertion']['total']
assert len(out)==len(checked)==len(baseline)==16
for t,v in out.items():
    k=v['plan']['upper'],v['total']
    assert k==(checked[t]['peak'],checked[t]['total']) and k<=baseline[t]
    print(t,k,baseline[t],v['method'],v['work']['states'] if 'states' in v['work'] else 0,checked[t]['work'].get('states'),v['observer']['roots'])
for collection in (out,checked):
    for label in ('work','construction','peak_work','observer'):
        values=sum((Counter({key:v for key,v in row.get(label,{}).items() if type(v) is int and key!="width"}) for row in collection.values()),Counter())
        print(label,values)
