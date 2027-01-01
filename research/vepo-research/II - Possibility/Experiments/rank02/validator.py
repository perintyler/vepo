from pathlib import Path
from difflib import SequenceMatcher

root = Path(__file__).resolve().parent.parent / 'cut01'
base = (root/'base.rs').read_bytes().splitlines(keepends=True)
head = (root/'head.rs').read_bytes().splitlines(keepends=True)
ops = SequenceMatcher(None, base, head, autojunk=False).get_opcodes()
merged = list(ops)
changed = [i for i, op in enumerate(merged) if op[0] != 'equal']
if len(changed) >= 2:
    a, z = changed[-2:]
    first, last = merged[a], merged[z]
    merged[a:z + 1] = [('merged', first[1], last[2], first[3], last[4])]

def replay(mask):
    out = []
    bit = 0
    for tag, i1, i2, j1, j2 in merged:
        if tag == 'equal':
            out.extend(base[i1:i2])
        else:
            out.extend(head[j1:j2] if mask & (1 << bit) else base[i1:i2])
            bit += 1
    return out

def classify(lines, r):
    if r < 1 or r > len(lines):
        return 'U'
    return 'P' if lines[r - 1] == b'}\n' else 'F'

records = []
for mask in range(4096):
    lines = replay(mask)
    cost = mask.bit_count()
    gain = sum((3 * i) % 7 - 2 for i in range(12) if mask & (1 << i))
    records.append((mask, cost, gain, classify(lines, 408),
                    classify(lines, 482), lines))

for rank, col in ((408, 3), (482, 4)):
    eligible = [rec for rec in records if rec[1] <= 8 and rec[col] == 'P']
    winner = min(eligible, key=lambda rec: (-rec[2], rec[1], rec[0]))
    print(rank, len(eligible), winner[0], f'{winner[0]:012b}',
          winner[1], winner[2], winner[3:5],
          repr(winner[5][rank - 1]), len(winner[5]))
