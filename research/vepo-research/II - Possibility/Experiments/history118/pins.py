from pathlib import Path
refs=Path(__file__).with_name('history.txt').read_text().splitlines()
assert len(refs)==241 and refs[16]=='6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b'
for i in range(120,241,24):
    print(refs[i])
    print(refs[i-16])
