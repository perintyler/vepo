from pathlib import Path
h=(Path(__file__).parent.parent/'history118/history.txt').read_text().splitlines()
assert h[0]=='d6036f206787580a4b0f6d8548b43e1579589ecf' and len(h)==241
for i in range(119,240,24):
    print(h[i]);print(h[i-16])
