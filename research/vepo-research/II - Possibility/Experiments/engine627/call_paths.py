"""Ground declarations through top-level named, renamed and glob use edges."""

from collections import defaultdict, deque

from attached_rules import TRUE
from migration_check import require
from rust_screen import endpoint


def target(path, current, inverse, files):
    if len(path) == 1:
        return current, path[0]
    direct = endpoint(path, inverse[current], files)
    if direct:
        return direct
    if path[0] not in ("crate", "self", "super"):
        child = files.get(inverse[current]+path[:-1])
        if child:
            return child, path[-1]


def graph(paths, records, files):
    """Signatures travel with the declaration even when the local name changes."""
    inverse = {p: key for key, p in files.items()}
    declarations, links, requests = set(), set(), set()
    for j, (src, items) in enumerate(zip(paths, records, strict=True)):
        for kind, _, _, k, names in items:
            if kind == "D":
                declarations.add((j, src, names[0], ("name",)))
            elif kind == "A":
                declarations.add((j, src, names[0], ("call", k)))
            elif kind == "C":
                ref = target(names, src, inverse, files)
                if ref:
                    requests.add((j, *ref, ("call", k)))
            elif kind in ("S", "E", "U"):
                fields = tuple(sorted(names[k:]))
                if len(fields) != len(set(fields)):
                    continue
                if kind == "S":
                    declarations.add((j, src, names[0], ("struct", fields)))
                else:
                    ref = target(names[:k], src, inverse, files)
                    if ref:
                        requests.add((j, *ref, (kind, fields)))
            else:
                require(kind in ("I", "G", "R"))
                path = names[:k]
                if k > 1 and path[-1] == "self":
                    path = path[:-1]
                ref = target(path, src, inverse, files)
                if not ref:
                    continue
                other, symbol = ref
                alias = names[-1] if kind == "R" else symbol
                if symbol != "*":
                    requests.add((j, other, symbol, ("name",)))
                if alias != "_":
                    links.add((j, src, alias, other, symbol))
    return sorted(declarations), sorted(links), sorted(requests)


def insert(family, term, work):
    """Retain an antichain of minimal sets."""
    work.charge("subset", len(family))
    if any(previous <= term for previous in family):
        return False
    family.difference_update([previous for previous in family if term < previous])
    family.add(term)
    return True


def provenance(declarations, links, work):
    """Least fixed point. An import cycle without a seed cannot support itself."""
    edges = defaultdict(list)
    for j, dest, name, src, original in links:
        edges[src, original].append((j, dest, name))
    data = defaultdict(lambda: defaultdict(set))
    queue = deque()

    def emit(path, name, signature, proof):
        if insert(data[path, name][signature], proof, work):
            work.charge("proofs", 1, 200000)
            work.charge("incidences", len(proof), 2000000)
            queue.append((path, name, signature, proof))

    for j, path, name, signature in declarations:
        emit(path, name, signature, frozenset([j]))
    while queue:
        path, name, signature, proof = queue.popleft()
        if proof not in data[path, name][signature]:
            continue
        for j, dest, alias in edges.get((path, name), []) + edges.get((path, "*"), []):
            work.charge("steps", 1)
            emit(dest, name if alias == "*" else alias, signature, proof | {j})
    return data


def matches(signature, request):
    if request[0] == "E":
        return signature == ("struct", request[1])
    if request[0] == "U":
        return signature[0] == "struct" and set(request[1]) <= set(signature[1])
    return signature == request


def covered(proofs, active):
    return any(all(active[i] for i in proof) for proof in proofs)


def supported(data, requests, donors, work):
    laws = {}
    for j, path, name, request in requests:
        proofs = set()
        for signature, family in data.get((path, name), {}).items():
            if matches(signature, request):
                for term in sorted(family, key=sorted):
                    insert(proofs, term, work)
        if not proofs or any(d[j] and not covered(proofs, d) for d in donors):
            work["skipped"] += 1
            continue
        laws[j, path, name, request] = sorted(tuple(sorted(t)) for t in proofs)
    return laws


def clauses(chunks, laws, work):
    """Distribute OR of proof conjunctions under the negated request guard."""
    result = set()
    for (j, *_), proofs in laws.items():
        rows = {frozenset(-t for t in chunks[j][2:4]) - {-TRUE}}
        for proof in proofs:
            need = {t for i in proof for t in chunks[i][2:4]} - {TRUE}
            after = set()
            for row in sorted(rows, key=sorted):
                for t in sorted(need):
                    work.charge("distribution", 1, 400000)
                    if -t not in row:
                        insert(after, row | {t}, work)
            rows = after
        result.update(tuple(sorted(row)) for row in rows)
    return result


def verify_paths(declarations, links, requests, paths, required, work):
    """Search backwards in an independently reparsed concrete file graph."""
    catalog = defaultdict(set)
    edges = defaultdict(list)
    for _, path, name, signature in declarations:
        catalog[path, name].add(signature)
    for _, path, alias, src, symbol in links:
        edges[path, alias].append((src, symbol))

    def reachable(path, name, request):
        stack = [(path, name)]
        seen = set()
        while stack:
            slot = stack.pop()
            if slot in seen:
                continue
            seen.add(slot)
            work.charge("backward", 1)
            if any(matches(signature, request) for signature in catalog[slot]):
                return True
            stack.extend(edges[slot])
            stack.extend((src, slot[1]) for src, _ in edges[slot[0], "*"])
        return False

    observed = {(paths[j], p, name, req) for j, p, name, req in requests}
    require(required <= observed)
    require(all(reachable(p, name, req) for _, p, name, req in sorted(required)))
