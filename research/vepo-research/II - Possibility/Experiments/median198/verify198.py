from pathlib import Path
D=Path(__file__).parent
def read(f):return {l[:3]:l.split(") (")[0]for l in (D/f).read_text().splitlines() if l[0].isdigit() and 'cap' not in l}
a,b=read('first.log'),read('second.log')
assert len(a)==12 and len(b)==15 and a.items()<=b.items()
print("matched",len(a),"gains",sum('gain 0.0'!=l[l.rfind('gain'):] for l in (D/'second.log').read_text().splitlines() if l[0].isdigit()))
