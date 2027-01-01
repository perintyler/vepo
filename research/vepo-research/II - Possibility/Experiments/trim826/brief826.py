from panel824 import read
for r in read("trim826"):
    print(r['key'],r['clip'],r.get('unknown'),r['work'])
    if r['clip']:print(r.get('front'),r.get('miss'),r.get('i'),r.get('bill'))
