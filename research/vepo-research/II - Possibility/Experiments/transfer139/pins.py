from pathlib import Path
from pair_synthesis import pins
E=Path(__file__).resolve().parent
h=(E/'history.txt').read_text().splitlines()
assert h[:241]==(E.parent/'history118'/'history.txt').read_text().splitlines()
prior=set((E.parent/'history118'/'pins.txt').read_text().splitlines())|{r for pair in pins().values() for r in pair}
for a,b in [(102,96)]+[(i,i-5) for i in range(126,223,24)]+[(i,i-16) for i in range(264,385,24)]:
    if a<len(h) and h[a] not in prior and h[b] not in prior:
        print(h[a])
        print(h[b])
