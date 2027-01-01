# A minimum universal base menu for paid reconfiguration

## Result

With per-transition, per-file integer switching prices, covering all single requests can be exponentially easier than covering all request sequences. The following values are proved for the observed spelling model on nine historical Vepo triples. Counts refer to distinct bases required in one fixed menu to attain the unrestricted optimum on every input of the indicated kind. A solver may generate the needed bases on demand. The count gives no runtime lower bound for such a solver.

|Triple|Legal bases|Single batch|All sequences|Free blocks|
|---|---:|---:|---:|---:|
|021|29201850157265588224|1|1|0|
|604|154618822720|2|6291457|24|
|513|1241514528|5|139265|20|
|120|23040|1|1|0|
|144|3725312|4|6|3|
|168|57344|2|8|5|
|192|557056|4|9|5|
|216|77824|1|1|0|
|240|3870720|2|2|1|

No fixed endpoints. The theorem allows arbitrary nonnegative integer prices, including zeros, and unbounded finite lengths. It also applies to all finite trees or all finite graphs. A restriction to one common price per change may give smaller answers.

## Characterization

Let legal states be order ideals on d blocks. At each vertex choose any service from a finite nonempty alphabet of integer modular gains. Maximize total gain minus the sum over edges of weighted Hamming disagreements. In the Vepo model select one of two whole-file arms on each changed path subject to lexical implications. Collapse mutually requiring paths. Each subset of target CLI call spellings induces a gain per block equal to avoided raw bytes of temporary target overlays needed for recursive spelling lookups. A whole-block disagreement price can be placed on any one member. No behavioral equivalence or buildability assumption.

Start L at top, replace by the greatest maximizer of each gain below L in turn. Start U at bottom, replace by the least maximizer above U. Repeat until unchanged. Modularity closes maximizers under join and meet. Any lower bound a maximizing every service below itself survives the first iteration scheme since joining it to a candidate cannot decrease the gain. Dually for an upper bound b maximizing every service above itself. At termination L,U are the extremal such bounds. Meeting U then joining L weakly improves each service by modularity, and can only remove disagreements. The image [L,L∪U] is isomorphic to ideals on F = U minus L by restriction and reinserting L. This common clamp, a specialization of [improving mappings](https://openaccess.thecvf.com/content_cvpr_2014/papers/Shekhovtsov_Maximum_Persistency_in_2014_CVPR_paper.pdf), gives sufficiency on any graph.

**Necessity even on paths.** Retain just strict updates of U in order on the left of a central vertex, and strict updates of L on the right in order from the outside in. On each arm enforce agreement between successive runs on just the previously established pins, ones in the current U or zeros outside the current L, as obtained after the outer run. For any desired ideal J on F require agreement into the center on J from the left and F minus J from the right. Use any service at the center. Each run consists of copies of the service that made its update, with all coordinates required equal internally.

Give each run one more copy than the sum of total gain ranges over the vertices closer to the center on its arm including the center, counting their copies. Charge more than the sum of all ranges on each enforced coordinate, zero elsewhere. Constant paths are feasible so no optimum breaks an agreement. Induct inward. The outermost run takes an unrestricted maximizer. More generally, conditional on established pins, sacrificing one unit per copy to choose a suboptimal allowed value cannot help. A maximizing replacement can always be extended inward while leaving the opposite arm at its own sequence of conditional maximizers. Indeed every conditional maximizer agrees on the newly established pins by extremality. The center can realize J by downward closure. Formally compare with a path of conditional maximizers on both arms, processing the first loss from the outside on each arm. Each losing arm loses more than all possible inner gains on that arm including the center. Arms without losses gain nothing. Hence every optimum realizes J at its center. Distinct J require distinct menu entries. Length may grow exponentially. Sol independently obtained a tree proof using copies with unit single-coordinate attachments in REVIEW.md. The gap can be exponential even on a star order where k incomparable leaves require a common bottom. One service rewards bottom absence, one rewards all the leaves. Static extremes suffice, F is the entire order and the count is 1+2^k.

## Certification and limits

For the lower bound compute F on singleton batches only. For an upper bound flag every block that can ever make a positive contribution on some path, and similarly for negatives, directly by set difference of rejection masks. Only the intersection of downward closure of positives and upward closure of negatives can need to vary. Outside it use the sign clamp of clamp227. These sets matched on eight systems. At 021 signs alone left 44 blocks, with 281303580673 ideals. A common optimal base from overlay218 suffices for every batch and all fees. Count induced ideals by splitting on membership of a pivot, removing its forced down-set or up-set, memoizing remaining masks. At 604, 1156223 parser nodes and 12842 propagation charges upstream, 43804 singleton term charges, 376 cuts with 77094 residual visits and 175 nonempty count states including controls. Compare 2^466 possible batches. No enumeration of the large menus. Tiny [tree dynamic programming](https://www.cs.princeton.edu/courses/archive/fall11/cos597C/reading/WainwrightJordan2008.pdf#page=32) checked 249 forced traces on 64 orders with 210872 pair transitions including explicit expanded runs on 43 orders. Longest compressed example denotes 2404 positions.

Private bc7436e771d256d67015a51da45b879bfe2c590201d5925041f8279b4ca0e2fd. Exact Git triples, discovery diagnostics and masks in toll213/data.log. Static certificates from overlay218. From Slot set E to this folder and run bash "$E/replay.sh". Evidence 93a0a66d805bd2a56f6b32f2355b30c3540ecbca501ebbdfdd936c05aef9d817 replayed. Next bound what short sequences at a common scalar fee can force.
