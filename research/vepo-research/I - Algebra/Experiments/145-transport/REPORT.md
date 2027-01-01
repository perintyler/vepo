# Transporting a finite Vepo verification observation

Suppose a revision audit needs a given sequence of paths, their UTF-8
bytes and their executable flags. With a trusted immutable projection
the following operations commute. Fetch each path separately and
collect the results, or project the revision once and read the same
paths in that projection. Every computation of the resulting sequence
is preserved by substitution. This is a conditional law. Independent
agreement between two accessors is a stronger observation.

In particular suppose the CLI and mounted view can diverge on any one
of m current paths. Even after seeing the full mounted view, proving
fresh agreement takes m single-path CLI calls in the worst case. On
a matching transcript alter an unqueried CLI value or mode. No other
observation changes. Similar reasoning applies to proving a negative
absence claim outside an enumerated set. A historical CLI receipt can
substitute only when continuity under the exact repository, immutable
ID, path and accessor semantics is part of the model. This distinction
is related to [verifying traces in Build Systems à la Carte](https://www.microsoft.com/en-us/research/wp-content/uploads/2018/03/build-systems.pdf).
Here the extra dependency is the accessor being audited.

## A bounded differential probe

projection.project takes a full Delta ID, expected Git base, expected
owner directory and independently obtained path list. It requests one
local isolated no-capture Vepo checkout. An isolated Python interpreter
runs a fixed reader with the requested paths as arguments. Check the
manifest against the intended repository, base and Delta, and check
the actual working directory against the mount. Check exact component
names including case and open relative to directory descriptors
without following symlinks. Read content and mode from the same
regular file. Use one canonical JSON value with path order and
cardinality verified. Reject extra bytes, unsupported objects,
bad encoding and process failures. One interpreter caches directory
name sets only during this quiescent mount.

This implementation assumes a trusted machine, tools, checkout and
reader, controlled regular source paths and system argument and output
limits. No untrusted project code should run. Caller-supplied path
coverage must itself be verified. No claim about deletions, unlisted
files, submodules, path aliases, concurrent changes, injected content
or hostile mounts follows. A runtime manifest is an identity check,
not an independent proof of the source bytes.

## Measurement

On the two adjacent saved revisions ending with AUDITS.md, the
initial reader matched every individual Vepo read for 355 and 358
controlled diff paths respectively, including three executables
each. They transferred 2,098,634 and 2,111,425 source bytes. Every
retained record agreed across revisions. Two checkout commands supply
the candidate observations otherwise fetched with 713 read commands.
The differential test used **both** methods. On the latter revision
caching directory names reduced the number of directory enumerations
from 1,078 to 23 by counting repeated proper path prefixes including
the root. The outputs agreed byte for byte. This does not establish a
wall-time speedup or fewer source bytes examined.

Run python3.13 -B -m unittest test_projection here. A native batch
accessor accepting a full ID and an explicit path sequence and
returning per-path type, status, bytes and mode would also enable
the independent direct side without hundreds of process invocations.
Until then retain independent checks where they are the control.

Sat Dec 19 20:00:05 UTC 2026 parent edafa8d19f7f1fb5b003bb1373ffdf6ccc1445552f0f908348447a4db0ce6f84 new d27d1a9d640e5053bcfec8e8d715aa3363b3d56a09c14b2b490299a8ee7ef1a0 op 3352. Clean CLI MCP 2bb27f6 sync lifted 0. Verified 358 retained and 3 additions modes bytes by ordinary direct control. Scoped vepo check fmt only passed host lockfile advisory, 377 direct tests passed. Independent Sol transport_audit identified split-view failure and independent obligation. Cost unknown. From Slot export PYTHONPATH="$PWD/research/delta-algebra:/Users/tyler/repos/vepo-research/I - Algebra/Experiments/145-transport" (replace experiment path as needed) then python3.13 -B -P on cache.py, saved replay output matched. panel.py initial comparison ran against initial.py content prior to listing reuse, reproduce by importing project from initial. Initial scope pilot missed scripts/, stopped before mount, corrected. Total experiment seven mounts including saved recheck and 713 direct differential observations besides standard checks and exploratory direct sample. No changes to controls. Next compare multiple independent engines on shared intervals.

Evidence manifest SHA-256 0f3cbf78b387124dfc37d63fb82d66d5181a359db8afe85d6c51ad7f42568a33.
