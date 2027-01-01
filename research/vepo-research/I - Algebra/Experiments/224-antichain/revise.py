from pathlib import Path
p=Path(__file__).parent/'antichain.py'
s=p.read_text().replace('from residuals import upsets','').replace('        self.base = tuple(down)','''        self.base = tuple(down)
        self.minimum = lru_cache(100000)(self._minimum)
        self.deadlines = {}''').replace('    @lru_cache(100000)\n    def minimum','    def _minimum')
s=s.replace('        self.witness(s.order, s.price+len(chosen), s.merges+merges, rules, out)','''        for _, d in rules:
            if d not in self.deadlines:
                maximal = d
                for v in _bits(d):
                    maximal &= ~(self.base[v] ^ (1 << v))
                self.deadlines[d] = tuple(_bits(maximal))
        self.witness(s.order, s.price+len(chosen), s.merges+merges, rules, out)''')
s=s.replace('        up = upsets(order)\n','').replace('            if d & up[i]:','            if any(order[j] >> i & 1 for j in self.deadlines[d]):').replace('            opts = [(i, j) for j in _bits(d & ~order[i]) if up[j] & d == 1 << j]','            opts = [(i, j) for j in self.deadlines[d] if not order[i] >> j & 1]')
p.write_text(s)
