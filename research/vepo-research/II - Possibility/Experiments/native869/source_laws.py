"""Strengthen the original caller theory, keeping its reward domain unchanged."""

from collections import defaultdict

from attachment_check import modules
from call_inventory import donor_labels, implications
from call_paths import clauses, covered, graph, matches, provenance, supported, verify_paths
from discover_callers import Inventory
from donor_response import labels
from migration_check import require
from order_blocks import Work
from rust_observations import check_positions, parse
from rust_screen import endpoint


def direct_rules(chunks, records, files, donors):
    """Restrict ordinary and generic calls and field checks to direct providers."""
    inverse = {path: key for key, path in files.items()}
    declarations = defaultdict(list)
    requests = set()
    for j, items in enumerate(records):
        src = chunks[j][0]
        for kind, _, _, k, names in items:
            if kind == "A":
                declarations[src, names[0]].append((j, ("call", k)))
            if kind not in ("C", "S", "E", "U"):
                continue
            if kind == "C":
                path, signature = names, ("call", k)
            else:
                fields = tuple(sorted(names[k:]))
                if len(set(fields)) < len(fields):
                    continue
                if kind == "S":
                    declarations[src, names[0]].append((j, ("struct", fields)))
                    continue
                path, signature = names[:k], (kind, fields)
            ref = (src, path[0]) if len(path) == 1 else endpoint(path, inverse[src], files)
            if ref:
                requests.add((j, *ref, signature))
    for j, p, name, request in sorted(requests):
        providers = {i for i, sig in declarations[p, name] if matches(sig, request)}
        if providers and all(not d[j] or any(d[i] for i in providers) for d in donors):
            yield j, tuple(sorted(providers))


class Grounded(Inventory):
    def __init__(self, problem, binary):
        super().__init__(problem)
        self.binary = binary
        self.discovery = Work()
        chunks = problem.chunks
        atlas = problem.a.atlas
        streams = dict(zip(atlas.paths, atlas.streams, strict=True))
        parts = [streams[p][t][1] for p, t, *_ in chunks]
        self.observations = parse(binary, parts, self.discovery)
        self.files = modules(problem.old) | modules(problem.new)
        donors = [donor_labels(problem, state, self.discovery)
                  for state in (problem.old, problem.new)]
        self.direct = list(direct_rules(chunks, self.observations, self.files, donors))
        paths = [row[0] for row in chunks]
        declarations, links, requests = graph(paths, self.observations, self.files)
        data = provenance(declarations, links, self.discovery)
        self.laws = supported(data, requests, donors, self.discovery)
        extra = clauses(chunks, self.laws, self.discovery)
        for j, providers in self.direct:
            extra.update(implications(chunks, j, providers))
        new = sorted(extra-set(self.clauses))
        self.clauses = self.clauses + new
        self.discovery.update(direct=len(self.direct), grounded=len(self.laws),
                              extra=len(new), links=len(links))

    def verify(self, image, x):
        return self._verify(self.binary, image, x, parse)

    def _verify(self, binary, image, x, read):
        """A route audit can supply a per-reader cache of complete file parses."""
        work = Work()
        chunks = self.problem.chunks
        mask = labels(chunks, x)
        groups = defaultdict(list)
        for j, active in enumerate(mask):
            if active:
                groups[chunks[j][0]].append(j)
        paths = sorted(groups)
        require(set(paths) == image.keys())
        parsed = read(binary, [image[p] for p in paths], work)
        check_positions([groups[p] for p in paths], chunks, self.observations, parsed)
        require(all(not mask[j] or any(mask[i] for i in heads) for j, heads in self.direct))
        required = set()
        for (j, p, name, signature), proofs in self.laws.items():
            if mask[j]:
                require(covered(proofs, mask))
                required.add((chunks[j][0], p, name, signature))
        verify_paths(*graph(paths, parsed, self.files), paths, required, work)
        work["active"] = len(required)
        return work
