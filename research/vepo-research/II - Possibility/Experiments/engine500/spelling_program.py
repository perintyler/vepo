"""Generate exact, incrementally selectable byte membership programs."""

from collections import defaultdict
from pathlib import Path

from spelling_cost import bits
from spelling_roots import retain
from spelling_source import require


def dense(mask, rank):
    """Expand consecutive index bits in increasing key order."""
    return sum(b for i, b in enumerate(bits(mask)) if rank >> i & 1)


def next_probe(table, keys, rows, free):
    if rows:
        return table.policy[keys, rows][1]
    return (free & -free).bit_length()-1


class Graph:
    """IDs 0 and 1 are rejection and acceptance. All edges decrease IDs."""

    def __init__(self, work):
        self.nodes = [None, None]
        self.index = {}
        self.work = work

    def intern(self, record):
        if record not in self.index:
            self.work.charge("nodes", 1, 500_000)
            if isinstance(record[0], int):
                self.work.charge("edges", len(record[1]), 2_000_000)
            self.index[record] = len(self.nodes)
            self.nodes.append(record)
        return self.index[record]

    def build(self, t, keys, negatives, free):
        self.work.charge("build", 1)
        if not keys:
            return 0
        if not free:
            return 1
        if keys.bit_count() == 1:
            word = t.words[keys.bit_length()-1]
            order = []
            while negatives:
                i = next_probe(t, keys, negatives, free)
                require(free >> i & 1)
                order.append(i)
                free ^= 1 << i
                negatives &= t.columns[i][word[i]]
            order.extend(b.bit_length()-1 for b in bits(free))
            return self.intern((word, bytes(order)))
        i = next_probe(t, keys, negatives, free)
        require(free >> i & 1)
        arcs = tuple((byte, self.build(t, keys & p, negatives & p, free ^ (1 << i)))
                     for byte, p in sorted(t.columns[i].items()) if p & keys)
        return self.intern((i, arcs))

    def verify(self, t, node, keys, sample, free):
        """Check each incoming context separately. Charge hits and misses."""
        self.work.charge("verify", 1)
        if node <= 1:
            require(not keys if not node else not free and keys.bit_count() == 1)
            return 0
        i, edges = self.nodes[node]
        if isinstance(i, bytes):
            require(keys == t.index[i] and len(edges) == free.bit_count())
            require(sum(1 << j for j in set(edges)) == free)
            self.work.charge("tail_steps", len(edges))
            total = 0
            for j in edges:
                total += t.weight(sample)
                sample &= t.columns[j][i[j]]
            return total
        require(free >> i & 1)
        require([b for b, _ in edges] == sorted(b for b, p in t.columns[i].items() if p & keys))
        total = t.weight(sample)
        for b, child in edges:
            require(0 < child < node)
            part = t.columns[i][b]
            total += self.verify(t, child, keys & part, sample & part, free ^ (1 << i))
        return total


def pool(strings):
    """A suffix may point into an already emitted string."""
    data = bytearray()
    offsets = {}
    last = b""
    for s in sorted(set(strings), key=lambda v: v[::-1], reverse=True):
        if not last.endswith(s):
            data.extend(s)
        offsets[s] = len(data)-len(s)
        last = s
    return data, offsets


def flatten(graph, arrays):
    # Remap to two contiguous ID ranges for branches and accepting runs.
    arrays.setdefault("nextid", [])
    heads = [i for i, node in enumerate(graph.nodes) if node and isinstance(node[0], int)]
    tails = [i for i, node in enumerate(graph.nodes) if node and isinstance(node[0], bytes)]
    ids = {q: i for i, q in enumerate([0, 1] + heads + tails)}
    arrays["program"] = [ids[q] for q in arrays["program"]]
    for i, edges in [(0, ()), (0, ())] + [graph.nodes[q] for q in heads]:
        arrays["pos"].append(i)
        arrays["offset"].append(len(arrays["testbyte"]))
        for b, child in edges:
            arrays["testbyte"].append(b)
            arrays["nextid"].append(ids[child])
    arrays["offset"].append(len(arrays["testbyte"]))
    for field, off, index in [("text", "textoff", 0), ("sequence", "probeoff", 1)]:
        values = [graph.nodes[q][index] for q in tails]
        data, offsets = pool(values)
        arrays[field] = data
        arrays[off] = [offsets[v] for v in values]
        require(all(data[j:j+len(v)] == v for j, v in zip(arrays[off], values, strict=True)))


def compile_tables(tables, work, prune=True, *, menus=None):
    a = defaultdict(list)
    graph = Graph(work)
    words, links = [], []
    for n in range(max(tables)+1):
        a["roots"].append(len(a["rootpos"]))
        a["fixed"].append(tables[n].fixed.bit_count() if n in tables else 0)
        a["mass"].append(tables[n].mass if n in tables else 0)
        if n not in tables:
            continue
        t = tables[n]
        require(t.n == n and n*t.mass < 2**32)
        flags = {}
        for b in bits(t.optional):
            words.append(t.words[b.bit_length()-1])
            flags[b] = []
            links.append(flags[b])
        if menus is None:
            positions = retain(t, work) if prune else list(range(n))
        else:
            require(prune)
            positions = menus[n]
            require(all(0 <= i < n for i in positions))
        require(positions == sorted(set(positions)) and positions)
        for i in positions:
            a["rootpos"].append(i)
            a["first"].append(len(a["label"]))
            free = ((1 << n)-1) ^ (1 << i)
            for byte, part in sorted(t.columns[i].items()):
                mask, fixed, sample = part & t.optional, part & t.fixed, part & t.sample
                if not (mask or fixed):
                    continue
                bucket = len(a["label"])
                require(bucket < 65536 and mask.bit_count() <= 16)
                a["label"].append(byte)
                a["start"].append(len(a["cost"]))
                for j, b in enumerate(bits(mask)):
                    flags[b].append((bucket << 16) | (1 << j))
                size = 1 << mask.bit_count()
                work.charge("entries", size, 2_000_000)
                for rank in range(size):
                    keys = fixed | dense(mask, rank)
                    negatives = sample & ~keys
                    q = graph.build(t, keys, negatives, free)
                    value = graph.verify(t, q, keys, sample, free)
                    require(value == (n-1)*t.weight(keys) + t.negative_cost(keys, negatives))
                    a["cost"].append(value)
                    a["program"].append(q)
        require(all(len(row) == len(positions) for row in flags.values()))
    require(len(a["rootpos"]) < 65536 and words)
    a["roots"].append(len(a["rootpos"]))
    a["first"].append(len(a["label"]))
    for word, items in zip(words, links, strict=True):
        a["updates"].append(len(a["change"]))
        a["change"].extend(items)
        a["lengths"].append(len(word))
    flatten(graph, a)
    return words, a


def emit(arrays, *, runtime=None):
    source = ["#include <stddef.h>", "#include <stdint.h>", "#include <string.h>"]
    total = 0
    for name, values in sorted(arrays.items()):
        row = values or [0]
        require(0 <= min(row) <= max(row) < 2**32)
        width = next(w for w in (8, 16, 32) if max(row) < 1 << w)
        total += width*len(row)//8
        source.append(f"static const uint{width}_t {name}[] = {{")
        for j in range(0, len(row), 32):
            source.append(",".join(map(str, row[j:j+32])) + ",")
        source.append("};")
    if runtime is None:
        runtime = Path(__file__).with_name("spelling_runtime.h").read_text()
    source.append(runtime)
    return "\n".join(source), total
