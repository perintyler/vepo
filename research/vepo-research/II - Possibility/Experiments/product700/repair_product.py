"""Navigate distinct priced sets of edit effects without solving each source model."""

from collections import defaultdict

from image_certificate import certify
from migration_check import require
from product_proof import DISCONNECT, HEADER, ITEMS, bill, subsets, verify
from repair_rules import toggle


def choose(bits, ids):
    require(type(bits) is int and 0 <= bits < 1 << len(ids))
    return frozenset(i for j, i in enumerate(ids) if bits >> j & 1)


def pareto(answers):
    return {key: mask for key, mask in answers.items()
            if not any(cost != key[0] and all(i <= j for i, j in zip(cost, key[0]))
                       for cost, delta in answers)}


class RepairProduct:
    """Split a source into an effect class, a local alias and preserved input bits."""

    def __init__(self, policy, doc, plan):
        self.policy = policy
        self.base_work = certify(policy, doc)
        self.choices = {i: (j, k, v, set(group)) for i, j, k, v, group in plan["choices"]}
        passive = dict(plan["passive"])
        self.anchor, self.work = verify(policy, doc, self.choices, passive)
        self.keys = sorted(self.choices)
        self.passive = sorted(passive)
        self.passive_count = 1 << len(self.passive)
        self.items = [policy.chunks[self.choices[i][1]] for i in self.keys]
        self.signals = {self.choices[i][1] for i in self.keys}
        self.patterns = defaultdict(list)
        for header in subsets(HEADER):
            for payload in subsets(ITEMS):
                record = self._answers(frozenset(), header, payload)
                signature = frozenset(record)
                require(all(not self.signals & d for _, d in record))
                self.patterns[signature].append((header, payload))
                self.work.charge("local", len(record))
        self.local = list(self.patterns)
        self.codes = {frozenset(d for c, d in s): k for k, s in enumerate(self.local)}
        require(len(self.codes) == len(self.local) == 71)
        self.count = len(self.local) << len(self.keys)
        self.inputs = self.passive_count << (len(self.keys) + len(HEADER) + len(ITEMS))

    def _answers(self, selected, header, payload):
        paid = {self.choices[i][1] for i in selected}
        flips = {self.choices[i][2] for i in selected}
        answers = {}
        for off in (False, True):
            local = {i+39 for i in header}
            if off:
                local |= {331, 343} | {i+39 for i in payload}
            for _, d, m in self.policy.records:
                delta = d | local | paid
                mask = m | (DISCONNECT if off else header) | flips
                answers[bill(self.policy, delta, mask), delta] = mask
        return pareto(answers)

    def fields(self, rank):
        require(type(rank) is int and 0 <= rank < self.count)
        bits, code = divmod(rank, len(self.local))
        return choose(bits, self.keys), self.patterns[self.local[code]]

    def select(self, rank, alias=0):
        selected, group = self.fields(rank)
        require(type(alias) is int and 0 <= alias < len(group))
        return self._answers(selected, *group[alias])

    def source(self, rank, alias=0, passive=0):
        selected, group = self.fields(rank)
        require(type(alias) is int and 0 <= alias < len(group))
        header, payload = group[alias]
        return toggle(self.anchor, selected | header | payload | choose(passive, self.passive))

    def rank(self, answers):
        signature = frozenset(answers)
        tags = set().union(*(delta for c, delta in signature))
        bits = sum(1 << j for j, i in enumerate(self.keys) if self.choices[i][1] in tags)
        local = frozenset(d - self.signals for _, d in signature)
        require(local in self.codes)
        rank = bits * len(self.local) + self.codes[local]
        require(frozenset(self.select(rank)) == signature)
        return rank
