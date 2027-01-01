from bind import *
sys.path.insert(0,str(root))
from audit import collect
rows=json.loads((base/'batch.json').read_text())
for binary in ['union','count0','countchecked','countunion']:
 results=list(collect(binary,rows))
 save(binary+'.json',results)
 print(binary,[(r['tag'],r['n'])for r in results[-6:]],flush=True)
 if binary=='union':
  reference=results
  payload=''.join(json.dumps(dict(paths=r['paths'],deltas=r['deltas']))+'\n' for r in rows)
  batch=list(map(json.loads,cli('syntax','--stream',data=payload.encode()).splitlines()))
  save('reports.json',batch)
  for i,(spec,result) in enumerate(zip(rows,batch,strict=True)):
   row=result['report']['results'][0]
   assert row['delta_id']==spec['deltas'][0]
   assert [a['path'] for a in row['files']]==spec['paths']
   if not spec['tag'].startswith('control-'):assert row['files'][:5]==batch[0]['report']['results'][0]['files']
   assert hashlib.sha256(json.dumps(result['report'],sort_keys=True).encode()).hexdigest()==reference[i]['sha']
 else:
  assert all(all(a[k]==b[k] for k in ('sha','parses','statuses'))for a,b in zip(results,reference,strict=True))
