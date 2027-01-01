# One extra level at the top is enough

Saved 0000cc309fc0b4066a59bdc600cb4dbef0c5507a765eb16ff2ee6dee57d84bae, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence bfd829e652b092c0a858fb2e7bf356e0b0d541a246478b15a4e3c4b25b65a0fd. The F418 three-edit storage saving survives binary replies in the second layer. With at most two memberships per site and q+q simultaneous reads in two rounds, a ternary first layer and one-bit second layer suffice for N∼q²/3 sites using q+N/2 records. In contrast if **every** record is any fixed Boolean function of its local edit indicators then at least N−O(q^(3/2)) records are needed. This extends the disjunct OR obstruction of F417 to nonmonotone summaries. Records have no access to nonlocal state. Counts of slots, response bits and mutable state bits are distinct resources.

## Boolean obstruction

Complement outputs to make empty responses zero. Call an incidence effective if a lone edit flips that record. Let P be the first read set and Q the second read set reached from all-zero first answers, deleting repeat reads. Every singleton flips a record in P∪Q. Sites entirely inside P∪Q give at most O(q^(3/2)) possibilities. Those with one effective membership have distinct singletons. Those with two give distinct graph edges without four-cycles, as opposite pairs flip the same four bits even for arbitrary local functions. Use the [standard common-neighbor count](https://mathweb.ucsd.edu/~jverstra/261B-Lecture3-2017.pdf).

Any remaining site has one membership inside P∪Q and one outside. A singleton whose only inside membership is in Q can be identified only by that Q record, allowing at most q such sites. The others flip a first bit. If they do not also flip their outside record then their entire singleton observation consists of that one first bit, allowing at most q more. Group the retained sites by their first record, discarding groups of size one at cost at most q.

Sol bit419 supplied the following simplification. Two edits in the same remaining group must flip their common first bit, since otherwise the empty path reads none of their external records. Now suppose two groups share an outside record. Choose a different base site from each group. Add a third edit at that shared record, in either group. Each group reports one in both cases. The shared record sees one effective edit either way, and all other records agree. This is a collision. Thus every retained site needs a distinct outside record, proving the lower bound.

## Ternary and parity

Use F418's subdivided regular bipartite graph. Read first counts clipped at two, then the parities at all incident external vertices of positive groups. This reveals all nonzero parities. In any two compatible configurations each first vertex has the same count parity. Indeed if more than one first vertex is positive none can exceed two. When only one is positive its parity equals the sum modulo two of the observed outside bits. Therefore the symmetric difference of two compatible edit sets has even degree everywhere, and if nonempty contains a cycle of length at most six. The graph has girth at least eight, impossible. This argument suggests a decoder by elimination on the queried subgraph.

## Evidence

Python3.13.12 -B offline.py reproduces first.txt. Exhaustive ternary and parity outcomes through q=12 and 48 sites distinguish every edit set through three. Boolean OR first with either OR or parity second fails. All eight local pair bit assignments on the reduced witness face either a masked pair or a third-edit swap. 690804 units including replay. Inference unknown. Next implement a deterministic decoder and test what information must persist for edits that can be undone.
