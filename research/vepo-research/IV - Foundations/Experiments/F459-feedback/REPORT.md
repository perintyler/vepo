# Two rounds or four for the same worst-case saving

Saved 6b86ffcdbaa51e2f7e6e84919d50ef0cf2e6052afebc97fd15d5ce75c8d02dce, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 80b3c3c947f71732665d148ccb49fb22d068c2ab5c5eabc4ae459753c1033298. Three independent groups have a unique minority site each. Known counts determine the majority bit, so normalize every site to its minority indicator. Sites can be read individually or through fixed disjoint pairs between groups. All pairings are specified up to symmetry by the three edge multiplicities a≥b≥c≥0, a+b≤3. Within-group pairs could add only complements of direct reads.

* Disconnected pair graph. Six questions required even with feedback. The untouched group needs two, the other two need at least four for nine possibilities. An adversary for each component acts independently to force its local worst-case depth, because every transcript leaves a product and queries affect one component.
* Connected path, including a doubled edge. Five questions require four rounds. The prediction of two was false.
* Triangle support. Five questions in two rounds. Ask the three triangle pairs first. Let their order be A0 B0, B1 C0, A1 C1. For outcomes 000 through 111 respectively, directly read the following site pairs in parallel, where each item represents two separate readings.

    A2 B2, A1 B2, A2 B1, A1 B1, A0 C2, A0 A1, A0 B1, A0 A1

Every terminal transcript identifies the three minority sites. It suffices to ignore any additional paired address. F458 excludes one round. The same grouping can run in parallel on disjoint triangles, with the closed form upper bound 2n−floor(n/3) for n groups admitting a packing of floor(n/3) triangles.

## Exact search

For each of eight topologies and each round cap 1 through 5, start with 27 candidates and depth five. At a batch of size k, partition by the k bits and recursively require all children solved with depth d−k and one fewer round. Try every nonempty subset of distinct nonconstant questions within budget. Eliminate any question having a side larger than 2^(d−1), since it can be placed first, and any batch having a cell larger than 2^(d−k). In the final round require at least ceiling log₂ of the candidate count. These exact eliminations plus memoization leave 538 charged actions and decisions per pass. Simulate returned policies on all states checking distinct transcripts. first.txt records every successful tree with direct indices 0 through 8 in group order, followed by the printed pairs. Outcomes are big-endian integers. Sol feedback459 independently ruled out the two-round simple path by the imbalance of the second questions in the largest first cell.

Python3.13.12 -B offline.py reproduces first.txt. 1076 units with replay. Inference unknown. Next seek scalable lower bounds for a fixed number of rounds with arbitrary matched sites.
