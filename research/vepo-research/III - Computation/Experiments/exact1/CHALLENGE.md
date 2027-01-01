# Independent challenge to exact1

Recorded 2026-12-19 UTC. I used the supplied contract and the prospective plan to build a synthetic Python oracle. The model uses symbolic object IDs and an exact deterministic verification predicate. It exercises four ordered target selectors that share a commit, root, directory, and two blobs. The reference follows declared fixture topology. The candidate follows the bytes returned by each acquisition. Both emit complete serialized rows, including target provenance, recipe, requested leaf order, successful payload bytes, and error phase and value.

## Falsifiers

With a valid first target, let the second target's root acquisition return missing and let the last two targets recover. The reference returns a root error for the second target. The executable that uses the earlier root witness to skip the read instead returns two successes for that target. Let the second root acquisition return same-kind bytes with a corrupt directory pointer. The reference reports a root integrity error. The executable that relies on the expected ID alone follows the pointer and reports a missing directory. The oracle caught both differences.

The bounded witness model passed 5,976 fault schedules across five budgets, for 29,880 comparisons of the complete ordered output and ordered acquisition trace. It also matched acquisition attempts, successful acquisitions, returned payload bytes, and parse calls for every comparison. The exhaustive set covers zero, one, or two faults across all 20 read sites with five fault values, plus every assignment with three or four faults on a designated set of four root and leaf sites. Faults include missing, I/O failure, wrong kind, wrong bytes, and same-kind bytes belonging to a different expected object. Some earlier faults short-circuit later scheduled sites. Separate fixtures varied namespace, base, recipe, and requested paths, including reordered and repeated paths, an absent path, and a non-ASCII blob.

## Observed counts

All verifier counts are symbolic calls. Both arms in each row used the same acquisition and parse counts.

| Case | Reads | Returned payload bytes | Parses | Direct verifier calls | Distinct verification inputs | Witness verifier calls | Probes | Equalities | Copied payload bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shared, 8 entries and 128 bytes | 20 | 100 | 8 | 20 | 5 | 5 | 20 | 15 | 25 |
| Shared, 4 entries and 128 bytes | 20 | 100 | 8 | 20 | 5 | 20 | 20 | 0 | 100 |
| Shared, 8 entries and 24 bytes | 20 | 100 | 8 | 20 | 5 | 20 | 20 | 0 | 100 |
| Shared, 8 entries and 1 byte | 20 | 100 | 8 | 20 | 5 | 20 | 0 | 0 | 0 |
| Unrelated bases, 8 entries and 128 bytes | 20 | 124 | 8 | 20 | 20 | 20 | 20 | 0 | 124 |
| Two identical corrupt roots, then recovery, 8 entries and 128 bytes | 14 | 66 | 4 | 14 | 6 | 7 | 14 | 9 | 25 |

The clean shared run retained five witnesses with 25 payload bytes at peak. Its exact equality calls received 150 operand bytes counting both sides. The repeated-corruption case submitted 80 operand bytes. The four-entry and 24-byte runs each peaked at four witnesses and 23 payload bytes. The unrelated-base run peaked at eight witnesses and 54 payload bytes. Operand sizes do not measure bytes examined, and retained payload omits metadata, source storage, temporary objects, and allocator costs.

## Bound and scope

Let (A) be the acquisitions on the ordered reference path. The effect-preservation contract requires (A) corresponding acquisitions. Even an output-only comparison on the all-success fixture can distinguish a skipped call by changing that call alone to a missing result. The candidate always obtains the same next response on a coupled tape of acquisition events. It checks kind, then uses a positive witness only when the expected identity, type, verifier domain, and complete newly returned payload are equal to the input of a prior success. The model has one fixed verifier domain. Equal verification input gives the same deterministic verdict. Namespace checks and parsing continue on the acquired bytes. This gives an inductive argument on acquisition and validation steps, including failures and later recovery.

Let (D) count distinct verifier inputs whose verdicts are required, including rejected ones. With an initially unknown deterministic black-box predicate, exact equality available, and no separate authorization evidence, a previously unverified input needs a query. A predicate that flips just that input's verdict agrees with every preceding query and can change the required result. One query per distinct input attains (D) with sufficient retention and reusable verdicts. The lower bound counts queries in that model. It supplies no lower bound on cryptographic work in Git, equality work, or total cost.

For positive-only reuse, let (P) be the number of distinct accepted verifier inputs, (F) the number of rejected verification occurrences, and (E) the number of repeated accepted occurrences without a retained exact witness. This witness policy uses (P+F+E) verifier calls. Clean sharing attains five when each witness fits and survives its reuse distance. A cyclic sequence of five objects reduced this FIFO policy to zero hits with four entries. Two identical corrupt roots expose a different gap because retaining positives still requires two rejection evaluations. Wrong kinds and acquisition failures do not enter the verifier counts. The bound assumes trusted immutable witness bytes, a fixed verifier domain, and an acquisition response tape coupled by observations at the read boundary. If execution time or other internal effects influence the backend responses, identical observed acquisition traces need independent justification.

This replay leaves actual Vepo read and digest counts, error formatting, grammar behavior, acquisition side effects, allocation costs, and total cost unmeasured. It supplies a regression criterion for them. The executable fixture's synthetic parser and object encoding are deliberately small, and the explored schedules form a finite subset of all possible backend behavior.

## Replay

With Python 3.13 available, run the replay from this directory.

```sh
python3.13 -B challenge.py
```

Replayed on Python 3.13.12. The assigned Vepo Slot was `/Users/tyler/.vepo/slots.noindex/vepo/slot-26` for `vfr-1219-computation`, owned by `/Users/tyler/repos/vepo`, with base `d6036f206787580a4b0f6d8548b43e1579589ecf` and local CLI `vepo 0.1.0 (2bb27f6, clean)`. The replay used the Python model entirely outside the Slot.
