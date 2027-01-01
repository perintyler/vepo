from pathlib import Path
p=Path(__file__).parent
s=(p/'dense.py').read_text()
a=s.index('        out = []')
b=s.index('        return tuple(out)',a)
s=s[:a]+'''        out = []
        incidence = {}
        union = 0
        for x in sorted(set(values),key=lambda v:(v.bit_count(),v)):
            bits = (1<<len(out))-1
            for i in _bits(union & ~x):
                if not bits:
                    break
                stats['tests'] += 1
                if stats['tests']>checks:
                    raise OverflowError(("absorption checks",dict(stats)))
                bits &= ~incidence[i]
            if bits:
                continue
            union |= x
            for i in _bits(x):
                incidence[i] = incidence.get(i,0)|(1<<len(out))
            out.append(x)
            stats['terms_saved'] += 1
            if stats['terms_saved']>terms:
                raise OverflowError(("provenance terms",dict(stats)))
'''+s[b:]
(p/'concessions.py').write_text(s)
