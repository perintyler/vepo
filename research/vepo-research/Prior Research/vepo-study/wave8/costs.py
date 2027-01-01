from analysis import *
def vector():
    usage=load('usage')
    calls=load('actions')
    groups={'authors':set(calls),'designers':{'v8d'+s.lower()for s in mods},'coordination':{'coordinator'}}
    groups['review']=set(usage)-set.union(*groups.values())
    out={}
    for k,ids in groups.items():
        raw=sum(usage[i]['usage']['total_tokens']for i in ids)
        net=raw-sum(usage[i]['usage']['cached_input_tokens']for i in ids)
        out[k]=dict(raw=raw,uncached_and_output=net,people=len(ids))
    out['totals']={k:sum(r[k]for r in out.values())for k in ['raw','uncached_and_output']}
    def flatten(node):
        if isinstance(node,dict):
            if 'rss'in node and 'cpu'in node:yield node
            else:
                for r in node.values():yield from flatten(r)
    results={}
    for k in ['filter','pool','integration','detection','historical','replicate/pool','replicate/integration','memory/checks13','memory/checks11','memory/checks14','counterexample']:
        rows=list(flatten(load(k)))
        results[k]=dict(n=len(rows),cpu=sum(r['cpu']for r in rows),maxrss=max(r['rss']for r in rows))
    out['first']=usage['coordinator']['first']
    out['cutoff']=usage['coordinator']['last']
    out['checks']=dict(cpu=sum(r['cpu']for r in results.values()),peak=max(r['maxrss']for r in results.values()),n=sum(r['n']for r in results.values()),breakdown=results)
    out['actions']=sum(map(len,calls.values()))
    return out
if __name__=='__main__':
    res=vector();save(base/'costs.json',res);print(res)
