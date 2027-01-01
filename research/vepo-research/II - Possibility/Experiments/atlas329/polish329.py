from pathlib import Path
import re
for p in Path(__file__).parent.glob('ordinal_*.py'):
    if p.name not in {'ordinal_rules.py','ordinal_diagram.py'}:continue
    s=p.read_text()
    s=re.sub(r'\n\n\nfrom ', '\nfrom ',s).replace(".'\nfrom ", ".'\n\nfrom ")
    s=s.replace('from migration_check', '\nfrom migration_check').replace('!= None','is not None')
    s=s.replace(')\n\n\nZERO =',')\nZERO =')
    s=s.replace("self.w.charge('kept', len(remap))","self.w.charge('kept', len(remap))\n        del visit")
    s=s.replace("    f = Diagram(w)","    require(len(order) < 10 ** 6)\n    f = Diagram(w)")
    s=s.replace("        z = ZERO","        require(c and len({abs(x) for x in c}) == len(c))\n        z = ZERO")
    s=s.replace("    return (total, archive, f)", "    f.unique.clear()\n    return (total, archive, f)")
    s=s.replace("        require(0 <= k < N)","        require(type(k) is int and 0 <= k < N)")
    s=s.replace("        bit = k >= left if model is None else model[v]", "        bit = k >= left if model is None else model[v]\n        require(type(bit) is bool)")
    s=s.replace("        key = (v, i, 0)", "        # Key lengths distinguish sum-out, multiplication and addition.\n        key = (v, i, 0)")
    s=s.replace("        left, r =", "        # Other factors give the same multiplier for both branches.\n        left, r =")
    p.write_text(s)
