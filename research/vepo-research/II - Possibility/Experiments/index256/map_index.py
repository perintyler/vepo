"""A bounded AND/OR index for byte-distinct solutions of binary tables."""

from math import prod

from products import bits


def labels(mask):
    for bit in bits(mask):
        yield bit.bit_length() - 1


def tables(versions, boxes):
    """One mask of supported neighbor labels per value and direction."""
    edges = [{} for _ in versions]
    for box in boxes:
        if len(box) != 2:
            raise ValueError("expected only binary forbidden products")
        for (i, mask), (j, bad) in (box, box[::-1]):
            row = edges[i].setdefault(j, [(1 << len(versions[j])) - 1] * len(versions[i]))
            for a in labels(mask):
                row[a] &= ~bad

    # Equal bytes must be interchangeable against *every* other label.
    domains = []
    for i, row in enumerate(versions):
        first = {}
        for a, buf in enumerate(row):
            b = first.setdefault(buf, a)
            if any(table[a] != table[b] for table in edges[i].values()):
                raise ValueError("aliases have incompatible supports")
        domains.append(sum(1 << a for a in first.values()))
    return tuple(domains), edges


class Index:
    """Zero in a domain key denotes an absent variable, never an empty domain."""

    def __init__(self, versions, boxes, work):
        if len(versions) > 160 or any(not 1 <= len(v) <= 16 for v in versions):
            raise OverflowError("expected at most 160 paths and 1 to 16 donors")
        self.domains, self.edges = tables(versions, boxes)
        self.versions = versions
        self.work = work
        self.nodes = [(None, ())]  # empty product
        self.memo = {}
        self.root = self._build(self.domains, list(range(len(versions))))
        self.memo.clear()
        if self.root < 0:
            raise ValueError("no legal map")

    def _close(self, key, queue):
        current = list(key)
        while queue:
            j = queue.pop()
            for i in self.edges[j]:
                if not current[i]:
                    continue
                support = self.edges[i][j]
                self.work.charge("supports", current[i].bit_count())
                keep = sum(1 << a for a in labels(current[i]) if support[a] & current[j])
                if not keep:
                    return None
                if keep != current[i]:
                    current[i] = keep
                    queue.append(i)
        return tuple(current)

    def _split(self, key):
        graph = {i: set() for i, mask in enumerate(key) if mask}
        for i in graph:
            for j, row in self.edges[i].items():
                if i < j and key[j]:
                    self.work.charge("active", key[i].bit_count())
                    if any(key[j] & ~row[a] for a in labels(key[i])):
                        graph[i].add(j)
                        graph[j].add(i)
        unseen = set(graph)
        parts = []
        while unseen:
            part = {min(unseen)}
            pending = list(part)
            while pending:
                more = graph[pending.pop()] - part
                part.update(more)
                pending.extend(more)
            parts.append(part)
            unseen.difference_update(part)
        pivot = max(graph, key=lambda i: (len(graph[i]), -key[i].bit_count(), -i))
        return parts, pivot

    def _build(self, key, queue):
        key = self._close(key, queue) if queue else key
        if key is None:
            return -1
        if not any(key):
            return 0
        if key in self.memo:
            return self.memo[key]
        self.work.charge("states", 1, 200_000)
        self.work.charge("key_slots", len(key), 8_000_000)
        parts, pivot = self._split(key)
        children = []
        if len(parts) > 1:
            pivot = None
            for part in parts:
                sub = tuple(m if i in part else 0 for i, m in enumerate(key))
                child = self._build(sub, [])
                if child < 0:
                    children.clear()
                    break
                children.append(child)
        else:
            for a in labels(key[pivot]):
                sub = list(key)
                sub[pivot] = 0
                changed = []
                for j, row in self.edges[pivot].items():
                    self.work.charge("neighbors", 1)
                    if sub[j] & ~row[a]:
                        sub[j] &= row[a]
                        if not sub[j]:
                            break
                        changed.append(j)
                else:
                    child = self._build(tuple(sub), changed)
                    if child >= 0:
                        children.append((a, child))
        node = -1
        if children:
            self.work.charge("edges", len(children), 250_000)
            node = len(self.nodes)
            self.nodes.append((pivot, tuple(children)))
        self.memo[key] = node
        return node

    def solve(self, price):
        """Integer price(path index, file bytes), including signed costs."""
        costs = [{a: price(i, self.versions[i][a]) for a in labels(domain)}
                 for i, domain in enumerate(self.domains)]
        if any(type(v) is not int for row in costs for v in row.values()):
            raise ValueError("integer prices required")
        return Optimum(self, costs)


class Optimum:
    """Count ties and retrieve a distinct optimum by zero-based rank."""

    def __init__(self, index, costs):
        self.index = index
        self.costs = costs
        values = []
        for i, children in index.nodes:
            index.work.charge("evaluate", len(children))
            if i is None:
                cost = sum(values[z][0] for z in children)
                count = prod(values[z][1] for z in children)
            else:
                cost = min(costs[i][a] + values[z][0] for a, z in children)
                count = sum(values[z][1] for a, z in children
                            if costs[i][a] + values[z][0] == cost)
            values.append((cost, count))
        self.cost, self.count = values[index.root]
        self.values = values

    def pick(self, rank):
        if type(rank) is not int or not 0 <= rank < self.count:
            raise ValueError("rank outside the optimal family")
        result = [None] * len(self.index.domains)

        def visit(node, k):
            i, children = self.index.nodes[node]
            if i is None:
                for z in children:
                    k, digit = divmod(k, self.values[z][1])
                    visit(z, digit)
                return
            for a, z in children:
                if self.costs[i][a] + self.values[z][0] != self.values[node][0]:
                    continue
                if k < self.values[z][1]:
                    result[i] = a
                    visit(z, k)
                    return
                k -= self.values[z][1]
            raise ArithmeticError("inconsistent rank interval")

        visit(self.index.root, rank)
        return tuple(result)

