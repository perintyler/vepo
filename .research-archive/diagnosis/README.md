# Scheduling independent checks after an integration failure

Use this research tool to decide which diagnostic check to run next when several failures share possible explanations. It never authorizes a merge, assigns blame, runs a probe or updates a Vepo ref. A witness records a discrepancy worth investigating. A second defect may still exist on the same edge.

Suppose A and B both fail a test T. A probe of A runs it against independent tests. A probe of T runs it against a reference implementation. A failure during either probe can justify further review of that endpoint. A passing probe rules out no other failure mechanism. If an independent failure would be irrelevant to a particular incident, use a more specific probe ID or omit that incidence. The caller chooses the semantics of a hit.

## A trusted round

Provide a JSON object on stdin to `python3 research/diagnosis/rounds.py`. For example, with placeholder full digests for illustration

```json
{
  "revision": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "context": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
  "incidents": {"one": ["code/A", "test/T"], "two": ["code/B", "test/T"]},
  "records": []
}
```

- Supply the exact saved reference Delta ID as revision. The context digest must bind the immutable inputs of each probe, including candidate revisions and content, test definitions, runner, environment and interpretation of outcomes. The tool does not read the store or authenticate these caller-supplied facts.
- The default degree rule selects the probe shared by the most pending incidents. Break ties by probe ID. Run the suggested probe on the bound inputs. Append a record with the returned `binding`, the probe ID as `probe` and one `result` from `hit`, `miss` or `unknown`. Rerun with the complete record list. Use unknown for infrastructure failure or inconclusive results. A record cannot be replaced within a round. The caller is responsible for preserving the log.
- Changing the Delta ID, context or incident map invalidates the old binding. Start fresh on target movement. Bind any new attempt to a new context. Use unique JSON keys. This is a local consistency check for trusted records.
- A hit moves incident edges to witnessed. Exhausted edges with no hit remain unresolved, including after unknown results. When next_probe is null, escalate unresolved incidents and inspect witnesses. Always verify the final integration independently.
- Set strategy to exact for at most 15 remaining probes to optimize expected probe count under independent one-half hit probabilities. This can require exponential work. The default degree strategy avoids that search. In the maintenance study it used the same number of checks.

## Model and proof

The lower-level function `witness.choose(edges, costs, chances, findings)` returns a probe ID or None and an exact Fraction for the optimal expected remaining cost. Use valid nonempty tuples of distinct strings, positive integer costs and independent Fraction hit probabilities strictly between zero and one. Findings map previously attempted IDs to hit, miss or unknown. Use small connected components. The pure function has no size guard.

Remove edges containing observed hits and delete all tried vertices from other edges. Omit empty edges from the scheduling problem only. Given residual family H, a hit at v removes all its incident edges and a miss removes v from them. Both children strictly reduce the vertex set. The optimum is the minimum over eligible v of

    cost(v) + p(v) V(hit child) + (1 - p(v)) V(miss child)

Independent components add because interleaving independent observations cannot improve any component's optimal expected cost. Each component's optimal first move is feasible globally. The least such ID gives the required tie break.

A singleton forces its vertex to be checked on every completion. An optimal policy can check it first, defer using the answer until the original policy asked, and skip newly irrelevant work. This proves equality of values. At the public root a nonmandatory action might tie and sort earlier, so the shortcut is internal only. A strict superset of a singleton still matters if the mandatory check misses.

Two vertices with identical families of incident edges after removing their own names have equal links. They cannot co-occur in an edge, because one link would contain the other vertex where its own link cannot. Swapping the vertices preserves the family. Equal costs and probabilities then give identical action values, so only the first representative is needed.

Run `python3 -B -m unittest discover -s research/diagnosis` for local tests. The independent oracle and recorded study are in the accompanying research archive.
