"""Bounded synthetic oracle for exact ordered reads and validation sharing."""

from collections import OrderedDict
from dataclasses import dataclass
from itertools import combinations, product
import json


PHASES = ("commit", "root", "directory", "leaf0", "leaf1")
FAULTS = ("missing", "io", "wrong-kind", "wrong-bytes", "foreign-bytes")


@dataclass(frozen=True)
class Target:
    name: str
    commit: str
    recipe: str = "word"
    paths: tuple[str, ...] = ("a", "b")


@dataclass(frozen=True)
class Graph:
    root: str
    directory: str
    leaves: dict[str, str]
    namespace_valid: bool


class Fixture:
    def __init__(self):
        self.objects = {}
        self.graphs = {}
        shared_commit = self.add("s")
        self.targets = tuple(Target(f"T{i}", shared_commit) for i in range(4))

    def add(self, prefix, namespace_valid=True, contents=(b"alpha", b"beta")):
        commit, root, directory, a, b = (f"{prefix}{part}" for part in "crdab")
        namespace = "ns" if namespace_valid else "elsewhere"
        self.objects.update({
            commit: ("commit", root.encode("ascii")),
            root: ("tree", f"{namespace}:{directory}".encode("ascii")),
            directory: ("tree", f"a:{a},b:{b}".encode("ascii")),
            a: ("blob", contents[0]),
            b: ("blob", contents[1]),
        })
        self.graphs[commit] = Graph(root, directory, {"a": a, "b": b}, namespace_valid)
        return commit


@dataclass
class Counts:
    attempts: int = 0
    acquired: int = 0
    payload_bytes: int = 0
    verifies: int = 0
    probes: int = 0
    equalities: int = 0
    equality_input_bytes: int = 0
    copied_payload_bytes: int = 0
    retained_entries_peak: int = 0
    retained_payload_peak: int = 0
    parses: int = 0


class Source:
    def __init__(self, objects, schedule):
        self.objects = objects
        self.schedule = schedule
        self.trace = []
        self.verified = set()
        self.counts = Counts()

    def find(self, ordinal, phase, expected_id):
        fault = self.schedule.get((ordinal, phase))
        self.trace.append((ordinal, phase, expected_id, fault))
        self.counts.attempts += 1
        if fault in ("missing", "io"):
            return fault
        if expected_id not in self.objects:
            return "missing"
        kind, payload = self.objects[expected_id]
        if fault == "wrong-kind":
            replacement_kind = "blob" if kind == "tree" else "tree"
            kind = replacement_kind
        if fault == "wrong-bytes":
            payload += b"!"
        if fault == "foreign-bytes":
            alternatives = (
                candidate for oid, (candidate_kind, candidate) in self.objects.items()
                if oid != expected_id and candidate_kind == kind and candidate != payload
            )
            payload = next(alternatives, payload + b"~")
        self.counts.acquired += 1
        self.counts.payload_bytes += len(payload)
        return kind, payload

    def verify(self, expected_id, kind, payload):
        # Symbolic predicate only. No Git digests or cryptographic assumptions.
        self.counts.verifies += 1
        self.verified.add((expected_id, kind, payload))
        return self.objects[expected_id] == (kind, payload)


def encode(rows):
    return json.dumps(rows, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def reference(source, fixture, targets):
    """Direct evaluator against fixture topology without an object cache."""
    rows = []
    for ordinal, target in enumerate(targets):
        graph = fixture.graphs[target.commit]
        outcome = [target.name, target.commit, target.recipe, []]
        rows.append(outcome)
        plan = (
            ("commit", target.commit, "commit"),
            ("root", graph.root, "tree"),
            ("directory", graph.directory, "tree"),
            *((f"leaf{i}", graph.leaves.get(path), "blob")
              for i, path in enumerate(target.paths)),
        )
        for phase, expected_id, expected_kind in plan:
            if phase == "directory" and not graph.namespace_valid:
                outcome[3].append(["namespace", "absent"])
                break
            label = target.paths[int(phase.removeprefix("leaf"))] if expected_kind == "blob" else phase
            found = source.find(ordinal, phase, expected_id) if expected_id else "absent"
            if isinstance(found, str):
                error = found
            elif found[0] != expected_kind:
                error = f"kind:{found[0]}"
            elif not source.verify(expected_id, *found):
                error = "integrity"
            else:
                error = None
            if error:
                outcome[3].append([label, error])
                if expected_kind != "blob":
                    break
                continue
            if expected_kind == "blob":
                source.counts.parses += 1
                payload = found[1]
                valid = payload.isalpha() and (
                    target.recipe == "word" or
                    (target.recipe == "upper" and payload.isupper())
                )
                if valid:
                    outcome[3].append([label, "ok", payload.hex()])
                else:
                    outcome[3].append([label, "parse"])
    return encode(rows)


class Witnesses:
    def __init__(self, source, entries, payload_limit, mutant=None):
        self.source = source
        self.entry_limit = entries
        self.payload_limit = payload_limit
        self.mutant = mutant
        self.items = OrderedDict()
        self.size = 0

    def read(self, ordinal, phase, expected_id, expected_kind):
        key = expected_id, expected_kind
        counts = self.source.counts
        if self.mutant == "skip-read" and key in self.items:
            return self.items[key], None
        found = self.source.find(ordinal, phase, expected_id)
        if isinstance(found, str):
            return None, found
        actual_kind, payload = found
        if actual_kind != expected_kind:
            return None, f"kind:{actual_kind}"
        if self.entry_limit and len(payload) <= self.payload_limit:
            counts.probes += 1
            prior = self.items.get(key)
            if prior is not None:
                if self.mutant == "id-only":
                    return payload, None
                counts.equalities += 1
                counts.equality_input_bytes += len(prior) + len(payload)
                if prior == payload:
                    return payload, None
        if not self.source.verify(expected_id, actual_kind, payload):
            return None, "integrity"
        if self.entry_limit and len(payload) <= self.payload_limit:
            replaced = self.items.pop(key, None)
            if replaced is not None:
                self.size -= len(replaced)
            while self.items and (
                len(self.items) >= self.entry_limit or self.size + len(payload) > self.payload_limit
            ):
                _, evicted = self.items.popitem(last=False)
                self.size -= len(evicted)
            self.items[key] = memoryview(payload).tobytes()
            self.size += len(payload)
            counts.copied_payload_bytes += len(payload)
            counts.retained_entries_peak = max(counts.retained_entries_peak, len(self.items))
            counts.retained_payload_peak = max(counts.retained_payload_peak, self.size)
        return payload, None


def word_payload(payload, recipe):
    alphabet = {
        "word": b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz",
        "upper": b"ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    }[recipe]
    if payload and all(character in alphabet for character in payload):
        return "ok", payload.hex()
    return ("parse",)


def candidate(witness, targets):
    """Follow freshly returned bytes and memoize only positive integrity work."""
    rows = []
    for ordinal, target in enumerate(targets):
        results = []
        rows.append([target.name, target.commit, target.recipe, results])
        commit, error = witness.read(ordinal, "commit", target.commit, "commit")
        if error:
            results.append(["commit", error])
            continue
        root, error = witness.read(ordinal, "root", commit.decode("ascii"), "tree")
        if error:
            results.append(["root", error])
            continue
        namespace, directory_id = root.decode("ascii").split(":")
        if namespace != "ns":
            results.append(["namespace", "absent"])
            continue
        directory, error = witness.read(ordinal, "directory", directory_id, "tree")
        if error:
            results.append(["directory", error])
            continue
        entries = dict(entry.split(":") for entry in directory.decode("ascii").split(","))
        for index, name in enumerate(target.paths):
            if name not in entries:
                results.append([name, "absent"])
                continue
            payload, error = witness.read(ordinal, f"leaf{index}", entries[name], "blob")
            if error:
                results.append([name, error])
                continue
            witness.source.counts.parses += 1
            results.append([name, *word_payload(payload, target.recipe)])
    return encode(rows)


def run_case(fixture, schedule, targets=None, budgets=((8, 128),), mutant=None):
    targets = fixture.targets if targets is None else targets
    direct = Source(fixture.objects, schedule)
    expected = reference(direct, fixture, targets)
    rows = []
    for entries, byte_limit in budgets:
        actual = Source(fixture.objects, schedule)
        output = candidate(Witnesses(actual, entries, byte_limit, mutant), targets)
        assert output == expected, (schedule, json.loads(expected), json.loads(output))
        assert actual.trace == direct.trace, (schedule, "trace", direct.trace, actual.trace)
        for field in ("attempts", "acquired", "payload_bytes", "parses"):
            assert getattr(actual.counts, field) == getattr(direct.counts, field), (schedule, field)
        assert actual.counts.retained_entries_peak <= entries
        assert actual.counts.retained_payload_peak <= byte_limit
        assert len(direct.verified) <= actual.counts.verifies <= direct.counts.verifies
        rows.append(actual.counts)
    return direct, rows


def schedules():
    sites = tuple(product(range(4), PHASES))
    for faults_at in range(3):
        for positions in combinations(sites, faults_at):
            for faults in product(FAULTS, repeat=faults_at):
                yield dict(zip(positions, faults))
    # Full product on one root and one leaf site after an initial warm target.
    focus = ((1, "root"), (1, "leaf0"), (2, "root"), (2, "leaf1"))
    for faults in product((None, *FAULTS), repeat=len(focus)):
        if sum(fault is not None for fault in faults) > 2:
            yield {site: fault for site, fault in zip(focus, faults) if fault is not None}


def print_counts(name, direct, rows):
    print(name, "reference", vars(direct.counts), "distinct", len(direct.verified))
    for row in rows:
        print(name, "candidate", vars(row))


def main():
    fixture = Fixture()
    budgets = ((0, 0), (8, 128), (4, 128), (8, 24), (8, 1))
    clean, clean_rows = run_case(fixture, {}, budgets=budgets)
    assert clean.counts.attempts == 20 and len(clean.verified) == 5
    assert [row.verifies for row in clean_rows] == [20, 5, 20, 20, 20]
    print_counts("clean", clean, clean_rows)
    unique_targets = tuple(Target(f"U{i}", fixture.add(f"u{i}", contents=(
        f"alpha{chr(65 + i)}".encode("ascii"), f"beta{chr(65 + i)}".encode("ascii")
    ))) for i in range(4))
    unique, unique_rows = run_case(fixture, {}, unique_targets)
    assert unique.counts.verifies == unique_rows[0].verifies == len(unique.verified) == 20
    print_counts("unique", unique, unique_rows)
    changed = (
        fixture.targets[0],
        Target("upper", "sc", "upper", ("b", "a")),
        Target("moved", fixture.add("n", namespace_valid=False)),
        Target("new-base", fixture.add("r", contents=(b"X", b"\xff")), "upper",
               ("missing", "a", "b", "a")),
    )
    run_case(fixture, {}, changed, budgets=budgets)
    changed_root = {(1, "root"): "wrong-bytes", (2, "root"): "wrong-bytes"}
    corrupt, corrupt_rows = run_case(fixture, changed_root)
    assert len(corrupt.verified) == 6 and corrupt_rows[0].verifies == 7
    print_counts("repeat-corrupt-then-recover", corrupt, corrupt_rows)
    for mutant, event in (("skip-read", "missing"), ("id-only", "wrong-bytes")):
        try:
            run_case(fixture, {(1, "root"): event}, mutant=mutant)
        except AssertionError as mismatch:
            print("falsifier", mutant, event, mismatch)
        else:
            raise AssertionError(f"oracle missed {mutant}")
    trial_count = 0
    for schedule in schedules():
        run_case(fixture, schedule, budgets=budgets)
        trial_count += 1
    print("exhaustive", trial_count, "schedules", trial_count * len(budgets), "comparisons")
    assert trial_count == 5976


if __name__ == "__main__":
    main()
