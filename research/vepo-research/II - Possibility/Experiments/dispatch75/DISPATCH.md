# Choose between two file-check schedules

Given two proposed schedules, find a smallest set of common checks to
request first. Use their answers to select one schedule. Then request
its remaining checks and recover an addressable product of source choices
from the confirmed entries. See [the acquisition model](ACQUISITION.md)
for local masks and the interpretation of checks.

## Example

From a Vepo checkout with the three pinned Git snapshots, use CPython
3.13.12 and run

    python3.13 -B research/possibility/dispatch.py research/possibility/dispatch021.json

The manifest supplies the volume goal, absolute edit ceiling and both
schedules. The union of the schedules is the optional set. All remaining
offers are trusted free choices. The planner identity binds this partition
and the catalog. The dispatch fingerprint also binds the schedules, goal,
ceiling and failure allowance. Fingerprints detect drift. The caller must
authenticate the observations and provide the exact checked bytes.

The command prints a dispatch ID and the first keys to check. Supply
--answers with a path to a JSON object containing that ID in "dispatch"
and a list of the confirmed first keys in "first". Run again to see
the requested second keys. Add their confirmations as "second" to
recover a product. A confirmation is a [path, local mask] pair.
Every omitted requested key consumes one failure. Unexpected and duplicate
keys, the wrong dispatch ID or more than two omissions raise an error.
A recovered product includes a global mask at address zero by default.
Use --address to select a different zero-based address. Keep the product
fingerprint with the address.

For trusted in-memory inputs the equivalent Python calls are

    from dispatch import dispatch

    policy = dispatch(planner, schedules, 10**12, 12263, failures=2)
    if policy is not None:
        second = policy.next_batch(policy.identity, first_passes)
        product = policy.recover(policy.identity, first_passes, second_passes)
        files = planner.catalog.family.materialize(product.decode(0))

Treat the planner and inputs as immutable. A None result means that no
common first batch allows these two schedules to meet the guarantee.
The tool does not acquire labels, compile Rust or execute proposed code.

## Why this works

1. Compute a volume upper bound per option with all offers available.
   Remove options that cannot appear in any product meeting the target.
   Losing access to other keys cannot make those options useful.
2. For each schedule consider every subset of up to two missing keys.
   Optimize using the surviving domains and forbidden rectangles. Within
   a schedule, two missing keys on one path are interchangeable if they
   have the same cost and belong to the same remaining forbidden rectangle
   coordinates. Swapping their identities preserves every constraint.
   Cache the decision by the multiset of these classes. Keep the actual
   identities for routing and recovery.
3. Collect every losing set for each schedule, including nonminimal ones.
   For opposite losses X and Y, the first batch must intersect their
   symmetric difference on common keys. Otherwise the same initial answers
   require opposite decisions. Hitting every difference suffices since a
   first transcript then has a safe continuation. Branch on each member
   of an unhit difference to find a minimum hitting set. Each difference
   has size at most four. An empty difference proves impossibility.
4. Choose the second schedule exactly when the initial transcript is the
   projection of a loss of the first schedule. Recompute the final product
   from the confirmed keys for that schedule and the trusted free menu.

## Fixture and limits

dispatch021.json has 296 free and 88 optional file choices across 151
changed paths. The 17 paths with previously observed syntax issues remain
fixed. Other changed files require a clean pinned Rust syntax observation
on each admitted byte projection. Empty bytes encode absence. This example
uses a different proposal pool from acquisition021.json. Both lists have
81 entries. A minimum initial batch of four keys distinguishes them.
There are 6644 schedule outcomes, 337 distinct decision solves and 432
opposite loss pairs. Four is minimal for these two supplied lists only.
The guarantee concerns the lexical product and per-file evidence under
the stated assumptions. It says nothing about build success.

Catalog and acquisition work limits apply per solver invocation. The
ceiling may exceed the all-offer minimum by at most 32. Each schedule
has at most 98 keys. There are at most 500 signature solves, five million
loss pairs, 100000 distinct differences, 100000 search states and five
million difference scans. Exceeding a limit raises OverflowError.
These are work bounds. Hitting-set search can still grow exponentially.
