"""Order-free certification of independently supplied named-line packets."""
from collections import Counter, defaultdict
from itertools import pairwise

from line_order import START, END


class Refused(ValueError):
    """The packets or a candidate assignment are inconsistent."""


def effects(job, packet):
    reads, consumed, made, removed = set(), set(), set(), set()
    index = 0
    for h in packet:
        reads.update(pairwise(h.span))
        if h.lo == h.hi and not h.payload:
            continue
        for link in pairwise(h.span[h.lo-1:h.hi+1]):
            if link in consumed:
                raise Refused("overlapping splices")
            consumed.add(link)
        removed.update(h.span[h.lo:h.hi])
        fresh = [(job, i) for i in range(index, index + len(h.payload))]
        index += len(h.payload)
        for link in pairwise([h.span[h.lo-1], *fresh, h.span[h.hi]]):
            if link in made:
                raise Refused("repeated output")
            made.add(link)
    return reads, consumed, made, removed


def constrain(edges, reads, kills, assignment):
    """Check a (possibly partial) version attribution for one named pair."""
    consumers = {}
    for j, owner in assignment.items():
        if j in kills:
            if owner in consumers:
                raise Refused("double consumption")
            consumers[owner] = j
    for j, owner in assignment.items():
        edges.add((owner,j))
        if j not in kills and owner in consumers:
            edges.add((j,consumers[owner]))


class Problem:
    def __init__(self):
        self.edges = set()
        self.sites = {}
        self.jobs = set()
        self.files = set()
        self.stats = Counter()

    def add(self, name, creator, size, packets, *, token_rules=True):
        """One entry per job per file. Discard the problem on Refused."""
        if name in self.files or creator in packets or size < 0 or creator < 0:
            raise Refused("invalid file creation")
        self.files.add(name)
        self.jobs.add(creator)
        self.jobs.update(packets)
        self.edges.update((creator,j) for j in packets)
        initial = [START, *((creator,i) for i in range(size)), END]
        sites = defaultdict(lambda: (set(),set(),set()))
        for pair in pairwise(initial):
            sites[pair][0].add(creator)
        deaths, users = {}, defaultdict(set)
        for job, packet in packets.items():
            if job < 0:
                raise Refused("invalid job")
            reads, kills, made, removed = effects(job, packet)
            for pair in reads:
                sites[pair][1].add(job)
                if pair in kills:
                    sites[pair][2].add(job)
                if token_rules:
                    for t in pair:
                        if t != START and t != END:
                            users[t].add(job)
            for pair in made:
                sites[pair][0].add(job)
            for t in removed:
                if t in deaths:
                    raise Refused("repeated token death")
                deaths[t] = job
        if token_rules:
            for token, uses in users.items():
                owner = token[0]
                if owner != creator and owner not in packets:
                    raise Refused("unknown token owner")
                self.edges.update((owner,j) for j in uses)
                if token in deaths:
                    self.edges.update((j,deaths[token]) for j in uses if j != deaths[token])
        for pair,(writers,reads,kills) in sites.items():
            if not writers or len(writers)-len(kills) not in (0,1):
                raise Refused("unbalanced link")
            self.stats['versions'] += len(writers)
            self.stats['reads'] += len(reads)
            if len(writers)==1:
                owner = next(iter(writers))
                constrain(self.edges, reads, kills, dict.fromkeys(reads, owner))
            else:
                self.stats['recurrent'] += 1
                self.stats['uncertain'] += len(reads)
                self.sites[name,pair] = writers, reads, kills

    def certificate(self, assignment):
        """Demand exactly the producer fields for recurrent pairs. Return a DAG."""
        edges = self.edges.copy()
        if len(assignment) != self.stats['uncertain']:
            raise Refused("unexpected certificate size")
        for site,(writers,reads,kills) in self.sites.items():
            selected = {}
            for j in reads:
                if (site,j) not in assignment or assignment[site,j] not in writers:
                    raise Refused("missing or unknown producer")
                selected[j] = assignment[site,j]
            constrain(edges,reads,kills,selected)
        closure(self.jobs,edges)
        return edges


def closure(jobs, edges):
    successor = {j:set() for j in jobs}
    indegree = dict.fromkeys(jobs,0)
    for a,b in edges:
        successor[a].add(b)
        indegree[b] += 1
    todo = [j for j in jobs if not indegree[j]]
    order = []
    while todo:
        j = todo.pop()
        order.append(j)
        for k in successor[j]:
            indegree[k] -= 1
            if not indegree[k]:
                todo.append(k)
    if len(order)!=len(jobs):
        raise Refused("cyclic dependencies")
    for j in reversed(order):
        for k in tuple(successor[j]):
            successor[j].update(successor[k])
    return successor


def propagate(problem, supplied, work):
    """Sound incomplete inference. A change of domains can force more edges."""
    assigned = supplied.copy()
    while True:
        edges = problem.edges.copy()
        for site,(writers,reads,kills) in problem.sites.items():
            known = {j:assigned[site,j] for j in reads if (site,j) in assigned}
            if any(w not in writers for w in known.values()):
                raise Refused("unknown source")
            constrain(edges, reads, kills, known)
        later = closure(problem.jobs, edges)
        work['closures'] += 1
        domains = {}
        progress = False
        for site,(writers,reads,kills) in problem.sites.items():
            end = {assigned[site,j]:j for j in kills if (site,j) in assigned}
            for j in reads:
                if (site,j) in assigned:
                    continue
                candidates = []
                for w in writers:
                    work['candidate_checks'] += 1
                    if w==j or w in later[j]:
                        continue
                    if w in end and (j in kills or j in later[end[w]]):
                        continue
                    if any(k in later[w] and j in later[k] for k in writers|kills):
                        continue
                    candidates.append(w)
                if not candidates:
                    raise Refused("empty domain")
                if len(candidates)==1:
                    assigned[site,j] = candidates[0]
                    progress = True
                else:
                    domains[site,j] = tuple(sorted(candidates))
        if not progress:
            return assigned, domains, edges
