from pathlib import Path
for s in Path(__file__).with_name('cycles.txt').read_text().splitlines()[:-1]:
    x=0
    seen=set()
    for c in s:
        seen.add(x)
        x^=1<<int(c)
    if len(seen)==16:print(s)
