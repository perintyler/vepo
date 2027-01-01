# Exact cost of a first batch under erasure

Saved aee01e23cc4f4185048baba833464a390fd3922121ea673d6136a797e5257d81, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 7ba48d1cd2ea4e482f8ce7233cc329267cc328c936d3028b4809d3b9e4c77540.

Positions 1..n. Allow all conflicting states and any negative obtained from a maximal safe cut by erasing at most d marks. Equivalently permit at most d empty pairs on a negative, since every safe state extends to a cut. Fix a first batch buying index sets A and B on their respective signs. Minimize worst combined reads with one remaining batch. Unlike [search with lies](https://www.sciencedirect.com/science/article/pii/0097316587900653) these are true observations of a damaged state and the goal is verifying safety.

The price is n plus the maximum, over integers 0≤L≤U≤n, of

    U−L + |A ∩ [1,L]| + |B ∩ (U,n]|.

For L<U retain only windows (L,U] with at most d members of each of A and B and with L+1 outside B and U outside A. Empty windows always qualify.

## Lower

For L=U use the clean cut. Its n pivotal zeros must all be read, plus the initial ones. For L<U take cuts L and U and erase all their first-purchased ones in the window. Observations now coincide. Through L all B must be read, and above U all A. In the window B_{L+1} is marked on the first tape and A_U on the second, so all A and B there respectively must be read, by single flips. Add the first purchases of outside ones.

## Upper

If the transcript fits no legal negative, declare positive. Otherwise let U be the largest possible A mark across compatible negatives (default zero) and L+1 the smallest B (default n+1). If L<U, all first reads in the window must be zero, since any one contradicts an extremal negative. In each of those two negatives, marks of one sign throughout the window were expected, bounding that sign's purchased count by d. Neither extremal mark could have been bought. Read all B through U, A above L. If any conflict remains even possible, a compatible negative cannot survive those reads. Indeed every surviving negative has all its unobserved A below all possible B, and conversely. For U≤L use the single cut U, reading all B through U and A above it. Charge as displayed.

## Failed prediction and test

Sol refuted the initial proposal to omit erased single-purchase boundaries. For n=3,d=1 purchase A2. A zero reply needs all other sites because cuts zero and three with A2 erased on the latter force both remaining A and all B. Original estimate five, corrected six. Python3.13.12 -B offline.py generates every safe state through four, every first mask and d up to n. It unions single-flip obligations for each reply, checks sufficiency by maximal positive completion and compares the price to the formula. 598336 inclusive units. Inference unknown. Next optimize the positions themselves.
