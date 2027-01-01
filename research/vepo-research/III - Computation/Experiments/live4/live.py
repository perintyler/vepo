"""One compressed radix tree per live file ordinal, grammar and length."""
from collections import Counter
from dataclasses import dataclass
from itertools import product
import json

@dataclass(slots=True)
class Node:
    sample: bytes       # alias to an already-live immutable saved file
    stop: int           # first branching offset, or length for a leaf
    children: dict

@dataclass(slots=True)
class Insert:
    parent: dict
    label: object
    sample: bytes
    mismatch: tuple | None

    def commit(self, work):
        # Exactly one file at an ordinal in this target, so these slots
        # cannot have been changed by another admission in the same commit.
        fresh=Node(self.sample,len(self.sample),{})
        work['leaves']+=1
        if self.mismatch is None:
            assert self.label not in self.parent
            self.parent[self.label]=fresh
        else:
            old=self.parent[self.label]
            offset,old_byte,new_byte=self.mismatch
            assert old_byte!=new_byte and offset<old.stop
            self.parent[self.label]=Node(old.sample,offset,{old_byte:old,new_byte:fresh})
            work['branches']+=1

def search(index, key, fresh, work):
    parent,label=index,key
    pos=0
    while True:
        work['lookups']+=1
        node=parent.get(label)
        if node is None:
            return None,Insert(parent,label,fresh,None)
        while pos<node.stop:
            a,b=fresh[pos],node.sample[pos]
            work['probes']+=1
            work['witness_reads']+=1
            if a!=b:
                return None,Insert(parent,label,fresh,(pos,b,a))
            pos+=1
        if pos==len(fresh):
            assert not node.children
            work['hits']+=1
            return node.sample,None
        label=fresh[pos]
        work['probes']+=1
        pos+=1
        parent=node.children

def validate(data):
    if b'\0' in data: return "nul"
    try: data.decode("utf8")
    except UnicodeError: return "utf8"
    return None

def observe(tape, strategy, counts):
    index,live,reads,results,admitted={},[],[],[],set()
    work=Counter()
    expected=0
    for target,row in enumerate(tape):
        pending=[]
        receipt=[]
        held=[]
        keys=[]
        for ordinal,(grammar,value,mode) in enumerate(row):
            reads.append((target,ordinal,grammar,value,mode))
            if isinstance(value,str):
                results.append((target,'unavailable',ordinal,value))
                break
            # Force a new acquired operand for each occurrence.
            data=bytes(bytearray(value))
            key=(ordinal,grammar,len(data))
            keys.append((key,data))
            expected+=int((key,data) not in admitted)
            work['bytes']+=len(data)
            work['files']+=1
            known=None
            if strategy=='radix':
                before=work['probes']
                known,edit=search(index,key,data,work)
                assert work['probes']-before<=len(data)
                if edit is not None: pending.append(edit)
            elif strategy=='last' and live and ordinal<len(live[-1]):
                g,prior=live[-1][ordinal]
                if grammar==g and len(prior)==len(data):
                    for i in range(len(data)):
                        work['probes']+=1
                        work['witness_reads']+=1
                        if data[i]!=prior[i]: break
                    else:
                        known=prior
                        work['hits']+=1
            if known is None:
                work['validations']+=1
                work['validation_bytes']+=len(data)
                error=validate(data)
                if error:
                    results.append((target,'unavailable',ordinal,error))
                    break
                known=data
            assert known==data
            held.append((grammar,known))
            receipt.append((ordinal,grammar,mode,known,known.find(b'!') if grammar=='a' else known.find(b'?')))
        else:
            live.append(held)
            results.append((target,'checked',receipt))
            admitted.update(keys)
            for edit in pending: edit.commit(work)
        work['insertion_plans']+=len(pending)
        work['max_pending']=max(work['max_pending'],len(pending))
    assert len(results)==len(tape)
    if strategy=='radix':
        assert work['validations']==expected
        assert work['leaves']==len(admitted)
        assert work['branches']<=len(admitted)-len(index)
        ids={id(data) for row in live for g,data in row}
        queue=list(index.values())
        while queue:
            n=queue.pop()
            assert id(n.sample) in ids and len(n.children)!=1
            queue.extend(n.children.values())
            work['edge_labels']+=len(n.children)
        assert work['edge_labels']==work['leaves']+work['branches']-len(index)
    counts.update(work)
    return reads,results

def compare(tape, totals=None):
    work={strategy:Counter() for strategy in ('cold','last','radix')}
    baseline=observe(tape,'cold',work['cold'])
    for strategy in ('last','radix'):
        assert observe(tape,strategy,work[strategy])==baseline
    assert work['radix']['validations']<=work['last']['validations']<=work['cold']['validations']
    if totals is not None:
        for s,v in work.items():
            totals.setdefault(s,Counter()).update(v)
    return len(baseline[0]),work

def main():
    def rows(tuples):
        return [[('a',value,(i+j)%2) for j,value in enumerate(row)] for i,row in enumerate(tuples)]
    tests={
        'review':rows([(b'a',b'aa'),(b'ab','missing'),(b'ab','missing'),(b'ab',b'aa'),(b'aa',b'aa'),(b'ab',b'aa')]),
        'restore':rows([(b'aa',),(b'ab',),(b'aa',)]),
        'alternating':rows([(b'x'*4095+bytes([65+i%2]),) for i in range(8)]),
        'late_misses':rows([(b'x'*4095+bytes([65+i]),) for i in range(8)]),
        'duplicates':rows([(b'aa',b'aa')]*8),
        'blocked':rows([(b'aa','missing')]*8),
        'invalid':rows([(b'',b'?'),(b'a',b'\xff'),(b'a',b'\x00\xff'),(b'a',b'b'),(b'',b'?')]),
        'all_bytes':rows([(bytes([i]),) for i in range(256)]*2),
    }
    for label,case in tests.items():
        reads,work=compare(case)
        print(label,reads,json.dumps(work,sort_keys=True))
        if label=='review':
            w=work['radix']
            assert (reads,w['files'],w['leaves'],w['validations'])==(12,10,4,6)
    choices=[('a',v,i%2) for i,v in enumerate([b'',b'aa',b'ab',b'ba',b'bb',b'bc',b'!',b'?',b'a',b'\x00',b'\xff','missing','denied'])]
    choices+= [('b',b'!',True),('a',b'aa',False)]
    total={}
    count=0
    for triple in product(choices,repeat=3):
        for last in choices[:10]:
            tape=[(x,('b',b'!',False)) for x in triple]+[(last,('b','missing',True)),(triple[0],('a',b'?',True))]
            compare(tape,total)
            count+=1
    print(count,'traces',json.dumps(total,sort_keys=True))
    assert count==33750

if __name__=='__main__':
    main()
