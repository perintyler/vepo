# Exact price of refining earlier evidence

Saved e75a4cc97bf289e8d9104cdfe6cc6953f8573699d267272d3e2b585f2bc55397, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 81142e6d56c47bac236dbc689e3b60e5f22e639a166a82dcb0d88e21a63604c3.

Existing comparison signatures give P, and we require signatures exactly Q, a finer noncrossing partition. For each complementary gap block F of Q as in F607, write down in cyclic order the P labels immediately preceding its gaps. Delete all labels occurring only once in this local word. Count equal circular adjacencies K_F in what remains, with zero for an empty word. The exact number of additional comparisons is

    sum_F ceil(K_F/2).

This joins the [Kreweras complement](https://users.math.msu.edu/users/earnshaw/research/kreweras.pdf) setup cost and the occupied-class final cost. A constant starting signature gives F607, while the discrete target gives F606 when all unresolved classes are occupied. Requirements here are on the entire transition axis.

To prove it, each test respecting Q joins gaps of some F. For a given F, tests belonging to F are constant on each sector between its successive gaps. They can implement any interval on this cyclic list of sectors. Tests belonging to any other G are constant across all of F's representatives (the last position of each sector), since G is wholly internal to one sector and cannot separate those representatives. Different representatives must end up distinct since an F test can separate any pair while respecting Q. Thus the local task is precisely to split the old equal labels, costing F606. Necessity follows by additivity.

Conversely if two positions must be distinguished, some F test respecting Q separates them by F606 reachability. They are in different F sectors. If their old labels coincide then all old F tests agree on their representatives. Old tests outside F also agree on the representatives. The representatives therefore had equal labels, and a new F test distinguishes them. That same test distinguishes the two original positions. All chosen tests respect Q. Sol independently used a planar forest proof.

The first implementation chose a gap after the later representative rather than after the earlier one. It failed at n=4. The corrected Python3.13.12 -B endpoints.py checks actual constructions and minimum costs by breadth-first search on separation masks, all 1771 comparable pairs with n=2..6. Maximum staged overhead rises to two at six. 1004739 inclusive units, failed draft preserved without replay. Inference unknown. Next relax exactness and price only distinctions that can change a subsequent action.
