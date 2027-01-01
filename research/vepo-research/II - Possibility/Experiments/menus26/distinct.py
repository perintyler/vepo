from measure import *
from menus import Menu
from line_edits import compile_family
from collections import defaultdict
from source import direct,fetch,pins
from math import log2
class Words:
    def __init__(self):
        self.node=[]
        self.intern={}
        self.memo={}
        self.count=[]
        self.work=0
        self.make(True,{})
    def make(self,final,edges):
        key=final,tuple(sorted(edges.items()))
        if key not in self.intern:
            if len(self.node)>=200000: raise OverflowError
            self.intern[key]=len(self.node)
            self.node.append(key)
            self.count.append(int(final)+sum(self.count[x] for x in edges.values()))
        self.work+=len(edges)
        if self.work>400000: raise OverflowError
        return self.intern[key]
    def prefix(self,records,v):
        for token in reversed(records): v=self.make(False,{token:v})
        return v
    def union(self,a,b):
        if a==b: return a
        stack=[(a,b)]
        while stack:
            self.work+=1
            x,y=stack[-1]
            if (x,y) in self.memo:
                stack.pop()
                continue
            f,p=self.node[x]
            g,q=self.node[y]
            children=dict(p)
            for token,j in q:
                i=children.get(token,j)
                if i==j: children[token]=j
                elif (i,j) in self.memo: children[token]=self.memo[i,j]
                else:
                    stack.append((i,j))
                    break
            else:
                self.memo[x,y]=self.make(f or g,children)
                stack.pop()
        return self.memo[a,b]
    def build(self,blocks,m):
        root=0
        rows=blocks.copy()
        while rows:
            guard,seq=rows.pop()
            if not guard:
                root=self.prefix(seq,root)
                continue
            opposite,old=rows.pop()
            assert guard>0 and opposite==-guard
            bit=1<<(guard-1)
            if m.optional&bit: root=self.union(self.prefix(old,root),self.prefix(seq,root))
            else: root=self.prefix(seq if m.low&bit else old,root)
        return self.count[root]

def collision():
    v=[(-1,[]),(1,[b'a\n']),(0,[b'a\n']),(-2,[b'a\n']),(2,[])]
    assert Words().build(v,Menu(0,3,0,0))==3

def examples(m,g):
    adverse=sum(1<<j for j,x in enumerate(g) if x<0)
    return [m.low,m.high,m.select(adverse&m.optional),m.select(m.optional&int('a'*((len(g)+3)//4),16))]

def menus(name):
    return [Menu(**q) for tag,c,a,q in json.loads(Path('results.json').read_bytes()) if tag==name and a is None]

def broad():
    idx=json.loads((base/'obligations11'/'sources.json').read_bytes())
    old,new=(fetch(idx,sys.argv[2],pins[i]) for i in (0,2))
    f=compile_family(old,new)
    row=next((c,g) for tag,c,g,_ in inputs() if tag=='02hunk')
    assert set(row[0])==set(f.clauses) and f.gains==row[1]
    check=direct(old,new)
    blocks=defaultdict(list)
    for p,x,v in f.blocks: blocks[p].append((x,v))
    total=0
    for m in menus('02hunk'):
        product=1
        conflicts=[]
        peak=work=0
        for path,rows in sorted(blocks.items()):
            bits=sum(int(x>0 and bool(m.optional>>(x-1)&1)) for x,_ in rows)
            if not bits: continue
            graph=Words()
            count=graph.build(rows,m)
            product*=count
            if count!=1<<bits: conflicts.append([path,bits,count])
            assert count<=1<<bits
            peak=max(peak,len(graph.node))
            work+=graph.work
            total+=graph.work
            assert total<=2000000
        print('hunks',m.optional.bit_count(),'log2 distinct',log2(product),'peak',peak,'visits',work,'collisions',conflicts)
        print('count',product)
    for m in menus('02hunk')[-2:]:
        for x in examples(m,f.gains):
            assert check(f.materialize(x))
    print('eight direct lexical checks')

def native():
    old,new,scopes,g,r,table,expand=instance(sys.argv[1])
    check=direct(old,new)
    data=json.loads((base/'relative17'/'answers.json').read_bytes())
    labels={(p,m):v for p,m,v in data['labels']}
    for menu in menus('relative'):
        distinct=1
        errors=0
        cells=0
        for p,scope in scopes.items():
            def sub(x): return sum(1<<i for i,v in enumerate(scope) if x>>(v-1)&1)
            values=set()
            a,b=sub(menu.low),sub(menu.high)
            for x in range(1<<len(scope)):
                if x&~b or a&~x: continue
                cells+=1
                values.add(table[p,x])
                if p in data['eligible']: assert labels[p,x]
                else: errors+=not labels[p,x]
            distinct*=len(values)
        print('native',menu.optional.bit_count(),distinct,cells,'out of scope issue cells',errors)
    m=menus('relative')[-1]
    for x in examples(m,g): assert check(expand(x))
    print('four direct lexical checks')
if __name__=='__main__':
    collision()
    broad()
    native()
