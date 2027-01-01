# A menu of bases for a third revision

Given a batch of Rust function names, reproduce the target revision's spelling lookups using one legal mixture of two local revisions and temporary replacements from the target. Prepare the menu once for any subset of the supported names. This research command reads all three revisions and never writes a proposed tree.

From the Slot with the pinned parser archives available, try the following.

```sh
python3.13 -B research/possibility/overlay_menu.py \
  0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 \
  551a7f51a598cfb1e99f026dfd95590e8cd4e543 \
  d6a66552d3a40af452bba197cec284890bd8ccb9 \
  --root build_commit_message --root lease_debug_op
```

Arguments are full IDs in old, new, target order. Omit the roots to list available names with an empty answer, or use `--all`. In Python construct `Overlay(old, new, target)` from trusted Rust path-to-bytes maps. Call `answer(names)` repeatedly to reuse the compilation within its cumulative work budget.

## Reading the result

* Start with the old Rust projection, replacing all paths in `newer` by their new versions. Missing or empty content means removal. Each bit in the hexadecimal base selects one entry in `groups`, least significant first. Groups are indivisible under the endpoint lexical implications. The program checks the original clauses.
* For this read, replace each path in `overlay` by its target version. This temporary layer is exempt from the base constraints. The sum of raw target lengths is `overlay_bytes`. No transport framing, compression, acquisition or base-switching cost is included.
* `minimum_bounds` gives a lower and upper bound on the number of bases needed to attain the optimum for **every** batch. Equal bounds certify the minimum. The upper menu always attains the exact minimum byte price per batch. A missing size proof leaves only the smallest menu size open.
* `witnesses` identifies batches with unique winners among surviving candidates. `dominated_by` lists removals in order. The three revisions in the example yield 480 names and a minimum of five bases. The example pair selects `0xcabe1fdfd`.

## What is observed

The root dictionary contains spellings recognized as called in the target CLI and defined somewhere in that projection. Follow recognized calls transitively within the shared dictionary. At each reached name compare the bag of function bytes per path, including multiplicities and absences, and outgoing spelling sets. This uses the pinned tree-sitter reader from trace_model.py including recovery. Parser flags are reported. The model does not resolve bindings, macros or types, prove buildability, or run target code.

Propagate requesting root sets through target calls to a fixed point. A local version at a path is rejected for every root reaching any mismatching lookup there. For a fixed base those paths rejected by the batch must be replaced. Conversely replacing them suffices by induction over traversal, including cycles. The selected answer is checked by walking the mixed lookup tables.

## Why a menu suffices

A positive preference for a file group exists if a root rejects old but accepts new on a positive-price path. A negative preference is the reverse. Every price difference on any batch has such a single-root witness. Keeping all preferences satisfied by a base can only reduce its charge, including on batches rejecting both donors.

For each positive group form its neighborhood of negative groups selected by importing it with its prerequisites. Include itself if negative. For every distinct union Z of neighborhoods, import all positive groups whose neighborhoods lie in Z, together with their prerequisites. This selects exactly Z among the negative groups. For any legal base, take Z from its selected positive groups. The constructed candidate preserves those groups and selects no extra negative groups. Thus it dominates the base on every batch.

This is a specialization of [maximal bipartite clique enumeration](https://research.nii.ac.jp/~uno/papers/04swat.pdf) in the compatibility graph. Processing h distinct neighborhoods costs O(hM) set unions for M results. M can be exponential. Two independent roots per incomparable group that respectively prefer old and new can force every ideal. Enumeration aborts above 2048 candidates.

For small menus an optional elimination test proves pairwise dominance. If only one path can favor the removed base, each root triggering that loss must guarantee enough offsetting savings on other paths even after any extra requests that preserve the loss. A later deletion preserves the guarantee by transitivity. Thus any hypothetical smaller menu can also be replaced by surviving candidates without increasing its size. Distinct unique winners force distinct slots. The bounded singleton and pair search can miss such witnesses. With three independent groups and private roots, a unique optimum can require three requests.

Use bounded trusted inputs. The reader accepts at most 318 nonempty path variants. The command caps the projection at 512 paths and 4096 roots. Further work limits can raise an error. A resource stop gives no answer.
