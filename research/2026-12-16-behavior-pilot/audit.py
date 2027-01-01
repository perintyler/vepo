"""Offline integrity and consistency check. Never imports the experiment drivers."""
from pathlib import Path
import json,hashlib,itertools
ROOT=Path(__file__).resolve().parent
def digest(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return digest(json.dumps(x,sort_keys=True,separators=(',',':')).encode())
def subsets(s):
    return {''.join(c) for n in range(len(s)+1) for c in itertools.combinations(s,n)}
def load(task):
    real=task in ('plans','independent','hash')
    d=ROOT/('out_field' if real else 'out_cal')
    meta=json.loads((d/(task+'.json')).read_text())
    rows=[json.loads(line) for line in (d/(task+'.jsonl')).read_text().splitlines()]
    assert meta['check']==digest((ROOT/'probe.py').read_bytes())
    assert meta['stable_refs'] and not meta['skipped']
    keys=meta['groups']
    if real:assert len(keys)<=12 and len(meta['changes'])<=4
    methods=['git','vepo']
    expected={(m,k,n) for k in keys for n in (1,2) for m in methods}
    if real:expected.add(('ordinary','PR' if task=='plans' else 'AB',1))
    assert len(rows)==len(expected)
    patches={}
    for path in sorted(d.glob(task+'-git-*.diff')):
        name=path.stem.split('-')[-1]
        text=path.read_text()
        assert text==(d/path.name.replace('-git-','-vepo-')).read_text()
        patches[name]=text
    proposals={k:''.join(line[1:] for line in s.splitlines(True)[3:]) for k,s in patches.items()}
    seen={}; matches={}
    for r in rows:
        m,k,n=r['method'],r['key'],r['attempt']
        expected.remove((m,k,n))
        assert r['executed'] and r['actual']==r['expected'] and r['base']==meta['base'] and 'error' not in r
        if m=='ordinary':assert r['id']==r['base']
        else:
            assert r['id']==meta['views'][m][k]
            if len(k)<=1:assert r['id']==meta['pins'][m][k]
        assert r['payload']==canonical(dict(task=task,inputs=meta['inputs']+meta['held'],tests=meta['tests'],proposals=proposals if n==2 else {}))
        if 'unknown' in r:assert task=='invoice' and k=='TI' and r['unknown']=='ModuleNotFoundError'
        else:assert set(r['replay'])==(set(proposals) if n==2 else set())
        ss=(r['expected'],r.get('observed'),r.get('unknown'),r.get('detail'))
        assert seen.setdefault(k,ss)==ss,(task,k,m,n)
        assert matches.setdefault((k,n),r.get('replay'))==r.get('replay')
    assert not expected
    assert meta['questions']['git']==meta['questions']['vepo']
    totals={m:dict(executions=sum(r['method']==m for r in rows),
                    attempts_ms=round(sum(r['ms'] for r in rows if r['method']==m),2),
                    pin_ms=meta['setup'].get(m,{}).get('ms',0)) for m in ['ordinary']+methods}
    return dict(meta=meta,records=rows,checks=proposals,patches=patches,totals=totals,
                source={k:(ROOT/'controls'/(task+'-'+k+'.diff')).read_text() for k in meta['changes']},
                observations={k:v[1] for k,v in seen.items()},replay={k:matches[k,2] for k in seen})
def audit():
    assert __debug__
    data={task:load(task) for task in ('plans','independent','hash','dashboard','invoice')}
    a=data['dashboard']['observations']
    assert [a[k]['requests'] for k in ('ABCD','ABC','ABD','ACD','BCD')]==[6,12,3,4,4]
    assert a['ABCD']['coverage']==a['ABC']['coverage']
    b=data['invoice']['observations']
    prices={0:0,1:3,59999:3,60000:3,60001:6,119999:6,120001:9,3600001:183}
    def ok(k):return b[k]['donor']=='pass' and all(b[k]['outputs'][str(x)][0]==v for x,v in prices.items())
    universe=subsets('TCAE')
    assert universe<=set(b)
    good={k for k in universe if ok(k)}
    assert {k for k in good if not ((subsets(k)-{k})&good)}=={'TC','TAE'}
    assert b['TX']['donor']=='pass' and not ok('TX') and not b['TD']['available'] and b['TI'] is None
    assert b['H']['outputs']==b['L']['outputs']
    assert [b[k]['outputs']['86400001'][1] for k in ['L','O']]==[86400,0]
    assert data['invoice']['replay']['O']['whole']=='pass'
    assert data['invoice']['meta']['questions']['git']['input']=='1001'
    assert data['plans']['meta']['questions']['git']['input']=='pkg/plans/a.md'
    assert {k for k,v in data['plans']['replay'].items() if v['visible']=='pass'}=={'P','PR','H','HR'}
    assert {k for k,v in data['plans']['replay'].items() if v['ignored']=='pass'}=={'N','NR'}
    c=data['independent']['observations']
    assert c['A']['urls']==c['']['urls'] and c['B']['versions']==c['']['versions']
    assert c['AB']==dict(versions=c['A']['versions'],urls=c['B']['urls'])
    h=data['hash']['observations']
    for k,v in h.items():
        assert v['ordinary'] and set(v['upstream'].values())==({'pass'} if 'B' in k else {'AttributeError'})
        assert v['cold']==v['warm']==(True if 'B' in k else 'AttributeError')
        assert v['pre']==('InvalidVersion' if 'A' in k else 'AttributeError')
    return data
if __name__=='__main__':
    data=audit()
    summary={k:v['totals'] for k,v in data.items()}
    for m in ('ordinary','git','vepo'):
        print(m, {field:round(sum(summary[k][m][field] for k in ['plans','independent','hash']),2) for field in summary['plans'][m]})
    (ROOT/'cost.json').write_text(json.dumps(summary,indent=2)+'\n')
    print('Verified',sum(len(d['records']) for d in data.values()),'attempts.')
