from panel840 import E,json
for r in map(json.loads,(E/'main.log').read_text().splitlines()):
 print(r['tag'],r['j'],r['plan']['scan'],r['plan']['prop'],r['compile']['liveproof'],sum(map(len,r.get('front',{}).values())))
for r in map(json.loads,(E.parent/'ablate838/main.log').read_text().splitlines()):
 if r['key']==143:print(r['tag'],r['j'],sum(r.get('counts',{}).values()),r.get('compile',{}).get('old'))
