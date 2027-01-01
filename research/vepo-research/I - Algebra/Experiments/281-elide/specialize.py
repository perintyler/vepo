from pathlib import Path
p=Path(__file__).parent
s=(p/'pilot.py').read_text()
s=s[:s.index('    def execute')]+'''    def bind(self,grants):
        if not grants.keys()<=self.jobs.keys():
            raise ValueError("unknown grant")
        jobs = {}
        for e,row in self.jobs.items():
            budget = grants.get(e,0)
            if type(budget) is not int or not 0<=budget<=self.capacity[e]:
                raise ValueError("invalid grant")
            compiled = []
            for p,old,new,guards in row:
                checks = []
                for key,optional in guards:
                    if budget and optional:
                        budget -= 1
                    else:
                        checks.append(key)
                compiled.append((p,old,new,tuple(checks)))
            jobs[e] = tuple(compiled)
        return Runner(MappingProxyType(jobs))

    def execute(self,host,path,grants,order=None):
        return self.bind(grants).execute(host,path,order)


class Runner:
    """Use the table created by Program.bind for one or more routes."""
    def __init__(self,jobs):
        self.jobs = jobs

    def execute(self,host,path,order=None):
'''+s[s.index('        """Return tree'):]
s=s[:s.index('            budget = grants.get',s.index('class Runner'))]+'''            for p,old,new,guards in self.jobs[e]:
                for key in guards:
'''+s[s.index('                    if old is not None:'):]
(p/'elide.py').write_text(s)
s=(p/'pilot-panel.py').read_text().replace('totals=Counter()','totals=Counter()\ncontrol=plan.bind({})\noptimized=plan.bind(grants)').replace('plan.execute({},path,{})','control.execute({},path)').replace('plan.execute({},path,grants)','optimized.execute({},path)')
(p/'panel.py').write_text(s)
