from pathlib import Path
p=Path(__file__).parent
s=(p/'packed.py').read_text().replace('from functools import lru_cache','')
s=s.replace('def obstructions', (p/'diagram.txt').read_text()+'def obstructions')
s=s.replace('    if not jobs','    dd = Decisions(jobs,terms,checks)\n    if not jobs').replace('return jobs,(),(),{}','return dd,0,0,{}')
s=s[:s.index('    def absorb')]+'''    weak = strong = 0
'''+s[s.index('    for ix,'):]
s=s[:s.index('        empty,minima')]+'''        empty,rules = [False,True],[0,0]
        for _,row in nodes[2:]:
            absent = False
            rule = 0
            for e,k in row:
                flag = tags[e]
                if flag:
                    child = dd.node(flag,0,1 if empty[k] else rules[k])
                else:
                    absent |= empty[k]
                    child = rules[k]
                rule = dd.either(rule,child)
            empty.append(absent)
            rules.append(rule)
        if ix<len(gaps):
            weak = dd.either(weak,rules[r])
        strong = dd.either(strong,rules[r])
    return dd,weak,strong,dict(stats,eligible=len(flags),screen=screen)
'''
(p/'concessions.py').write_text(s)
