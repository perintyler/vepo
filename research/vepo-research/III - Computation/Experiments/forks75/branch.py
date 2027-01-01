from adapter import Family
from compiler import positions,model
from dataclasses import dataclass,asdict
@dataclass(frozen=True)
class Edge:
    pin:str
    parent:str
    before:str
    after:str
    index:int
    sign:int
    state:int
def derive(pin,parent,prior,old,data,digest):
    if len(data)!=len(model):raise ValueError('width')
    if not prior:
        if old is not None or any((u not in (10,32) if v==64 else u!=v) for u,v in zip(data,model)):
            raise ValueError('root')
        state=sum((2 if j<6 else 1)*(data[p]==10) for j,p in enumerate(positions))
        return Edge(pin,parent,'<missing>',digest(data),-1,0,state)
    if prior.pin!=parent or prior.after!=digest(old):raise ValueError('predecessor')
    changes=[j for j,(u,v) in enumerate(zip(old,data,strict=True)) if u!=v]
    if len(changes)!=1 or changes[0] not in positions:raise ValueError('scope')
    p=changes[0]
    if data[p] not in (10,32):raise ValueError('literal')
    sign=1 if data[p]==10 else -1
    j=positions.index(p)
    state=prior.state+sign*(2 if j<6 else 1)
    assert 0<=state<19
    return Edge(pin,parent,prior.after,digest(data),j,sign,state)
class Branch(Family):
    def __init__(self,read,digest,witness,edges,table,exe,probe,recipe):
        super().__init__(read,digest,edges,model,exe,probe,recipe)
        self.cache=dict(edges)
        self.trusted=dict(edges)
        self.witness=dict(witness)
        self.table=table
    def project(self,data,event):
        pin=event['pin']
        edge=self.cache.get(pin)
        if edge!=self.trusted[pin] or edge.pin!=pin or edge.after!=self.witness[pin,'case.go'].digest:
            event['reject']='state'
            return False,None
        event['edge']=asdict(edge)
        label=self.table[edge.state]
        self.cost['lookups']+=1
        if label=='clean':return True,None
        l,c,msg=label.split(':',2)
        return True,dict(line=int(l),byte_column=int(c),message=msg)

