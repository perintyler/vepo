"""Descriptive comparisons within task, model and protocol, never across units."""
from pins import *
from collections import Counter
def widths():
    rows={}
    def add(group,name,admitted,correct,raw,net):
        rows.setdefault(group,{})[name]=dict(admitted=admitted,correct=correct,raw=raw,net=net)
    for prefix in ('meter','meter/shared'):
        for name,row in read('../'+prefix+'/summary')['teams'].items():
            u=row['usage']
            add(prefix+'/'+name[:-1],name[-1],row['inference_scores']['16000'],row['score'],u['raw'],u['noncached'])
    for n in (3,4,5,6):
        for name,r in read('../wave'+str(n)+'/results')['teams'].items():
            u=r['usage']
            add(str(n)+'/'+name[:-1],name[-1],r['accepted'],r.get('score',r['accepted']),u['total_tokens'],u['total_tokens']-u['cached_input_tokens'])
    for path in ('wave8','wave8/replicate'):
        for k,r in read('../'+path+'/results')['portfolios'].items():
            if k in ('general','specialists','pairs'):
                add(path,str(len(r['people'])),r['score'],len(r['faults']),r['raw'],r['net'])
    for name,r in read('../wave9/results')['rows'].items():
        model='sol' if name.startswith('sol')else 'luna'
        add('9/'+model,name[len(model):],r['caps'][2],len(r['coverage']),r['total'],r['net'])
    stats={}
    for metric in ('admitted','correct'):
        counts=Counter()
        wins=[]
        for group,arms in rows.items():
            solo=arms['1']
            for key,team in arms.items():
                if key=='1':continue
                q=team[metric]-solo[metric]
                counts['win'if q>0 else 'tie'if q==0 else 'loss']+=1
                if q>0:wins.append(group+'/'+key)
                if q<=0 and team['net']>solo['net'] and team['raw']>solo['raw']:counts['dominated']+=1
                if team[metric]*solo['net']>solo[metric]*team['net']:counts['net_rate_win']+=1
                if team[metric]*solo['raw']>solo[metric]*team['raw']:counts['raw_rate_win']+=1
        stats[metric]=dict(counts=counts,wins=wins)
    return dict(groups=rows,stats=stats)
if __name__=='__main__':
    d=widths();save('width',d);print(d['stats']);print(len(d['groups']),list(d['groups']))
