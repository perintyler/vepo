# Last-reset decomposition for the 021 distance distribution

A single exact histogram now covers all 852748052607392259690494039440727474176 ordered pairs of legal 021 mixtures. Mean minimum principal edits 28.9971193695 against 30.6274703557 by directly fixing each wrong maximal one or minimal zero. Both maxima 59. This completes the 16 pinned syntax families of square194. The savings in mean actions and the cost of computing the distribution are separate quantities.

## Structural result

In the finite group order choose h in a core C. Outside it allow mutually incomparable branches such that each branch vertex is above exactly the principal ideal of h in C and below no core vertex. Remove that principal ideal, then take every component wholly above h as a branch. Incomparability across components ensures the condition. Treat isolated vertices separately. [Gnad and Hoffmann](https://www.sciencedirect.com/science/article/pii/S000437021730173X) condition independent leaf paths on a center path. Here the effects of the whole center path needed for optimal costs reduce to whether there was a last reset at or below h. Even unequal branches can combine.

If the target omits h, only core distance matters. Otherwise take a minimum of two sums.

* With no such reset, pay the best core cost forbidding those resets plus isolated distances for each branch from its actual starting state.
* With a reset, pay the best core cost requiring at least one, plus isolated branch distances from empty.

If any target branch is nonempty, permit free import of h in the reset-free suffix, including the entire first case. All branch imports project to +h, all branch removals disappear. Before a last reset a projected +h can cost one. That reset clears every branch. Afterwards at most one projected import changes the core. It can use the first addition from an initially empty branch that must finish nonempty. With no nonempty target and h absent at the suffix start, all branches start and end empty, so an effective import can pay its own projection cost. This proves the lower bound and constructs a realizing word by scheduling remaining branch moves last. If h is absent at the end, any core path clears initially present branches or they started empty. Sol independently checked the projection including these boundary cases in REVIEW.md.

Use the integer diagrams of square194. For target h present, direct frontier repairs need no reset at or below h. Close that upper function under all permitted moves in paid and free modes. Prepend one reset then close under all ordinary actions to get the two required-reset costs. A feasible bound after the chosen reset is one plus core size. The shortest prefix to any realizable pre-reset configuration takes at most core size by direct repair. Compute unrestricted distances separately. Count joint occurrences of the five costs and h flags, and for each branch the two distances and nonempty flags. Convolve counts by sum and OR. Join only compatible endpoint flags and convolve the isolated Hamming distribution.

## Bounded evidence

At h=76 a 14-group core, 40 branches and eight isolated groups replace 77 joint variables. The structural probe found 34 identical leaves, but the solution uses a shared prerequisite and no twin-specific formula. The core had 55 joint records and the combined branches 2245. The optimizer built 3571 nodes including terminals and used 53985 computed entries, 6832 joint propagation steps, 141160 branch products and 123475 core joins. Both generic orders had exceeded the 400000 entry cap. Direct-only cost needed 34804 computed entries. These are operation counts without wall-clock inference.

All 34 previous full targets and 800 fresh real plans agreed with words193. The latter were replayed explicitly and include 400 uniform rank pairs, 214 of which improved, plus 100 conditioned on each combination of h flags. Exact histogram total and zero diagonal match navigator192. BFS on 100 tiny posets validated every one of 29439 legal pairs and histograms. A wide core can retain the hardness result of square194. No compilation or behavior claim.

At 84164683a81bf8949dbe86906bcc79f8847ffde3902f2503857c3e8babb4ccfd use bash "$E/replay.sh" in Slot with E this folder, inputs from words193/second.log and the same saved order_pairs.json pins. Stages exercised individually, wrapper syntax checked. Evidence ef1487498a8ff359fb387645b9ace14f58ba59f2e53ffc756fc14760f86e3b7f. Next turn the decomposition into an automatic compiler and recover shortest witnesses without enumerating paths.
