# A geometric state for unfinished investigations

Saved e75a4cc97bf289e8d9104cdfe6cc6953f8573699d267272d3e2b585f2bc55397, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 285b3873efb5110fac9e248ab7cd1b1862e8c8651973a2aae8159c7261bd84df.

In F605 fix a realized comparison history. Partition the circle of possible transitions by their full signatures. Ignore empty classes and classes of size one, retaining the circular order of all positions of the other classes. Assume arbitrary independent input choices for each label given the observations. Write K for the number of circular adjacencies with equal class on both sides in the reduced word. The exact remaining simultaneous comparison cost is ceil(K/2).

## Geometry

Realizable partitions are exactly the [noncrossing partitions of Kreweras](https://users.math.msu.edu/users/earnshaw/research/kreweras.pdf). No two classes can alternate ABAB on four positions, since some observed bit distinguishes A from B and an interval changes membership at most twice around the circle. Conversely every noncrossing partition has a consecutive block. For example choose a block of minimum linear hull length. Any point in its hull belonging to another block would force that entire block inside by noncrossing. Test the consecutive block and remove it. Recurse and expand each later query to keep the removed block together. Complement a circular query when necessary to make it a linear interval. This realizes the partition, including on an actual run by assigning a label to each desired class. Deletion preserves noncrossing.

Each equal adjacency in the reduced word must be cut since a label may occupy either side. This costs at least K endpoints in disjoint gaps. Conversely these endpoints suffice. Between any two consecutive copies of a class in cyclic order, either they are adjacent or the interior is a nonempty union of complete classes by noncrossing. Each such class has size at least two. A minimum-hull class there supplies an equal adjacency. Thus both ways around the circle between any two positions of the same class contain a required cut. Pair opposite required endpoints as in F605. If K is odd, duplicate one endpoint next to itself before pairing. When any class remains K≥2, so no pair uses identical endpoints. Distinct regions receive distinct signatures. With no unresolved class take no queries.

## Counterexample

For h≥2 compare 11 22 ... hh to 12...hh...21, writing class labels in order. Both partitions occur and may have one path per class. All classes have size two. The first costs ceil(h/2) and the second only one. Sol showed that the disjoint-arc allowance is always sufficient even on arbitrary arrangements. Nesting can make it arbitrarily loose, though any earlier cost of creating that geometry still matters.

Python3.13.12 -B offline.py verifies reachability and optimality against raw interval panels on all 195 noncrossing partitions of two through six positions, taking all classes occupied. 681590 inclusive units. Inference unknown. Next price the earlier cost of creating the partition using its dual on the gaps.
