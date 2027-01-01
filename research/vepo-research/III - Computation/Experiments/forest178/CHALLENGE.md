# Independent paper challenge

UTC 2026-12-19T20:11:48Z. Paper derivation only. Inference cost unknown. Inputs were the forest178 plan and packing175 intact unframed prices.

The packing175 prices admit a single pointwise optimal one-visit controller for both returned live files and row bytes on every hidden live subset. The argument applies to arbitrary bipartite multigraphs built from those price types, including parallel rows. With other prices the two objectives can disagree on a single live subset.

## Forced observations and forest accounting

Write (w_v) for the singleton price of class (v). For row (e=uv), write (p_e) for the packed price, (m_e=min(w_u,w_v)), and (d_e=w_u+w_v-p_e). Assume `max(w_u,w_v) ≤ p_e ≤ w_u+w_v` and gate-failure row bytes independent of the selected menu. At the sole visit to a live row every unseen endpoint must return immediately. Otherwise the completion with every future gate dead leaves that endpoint unobserved. Full support and the absence of future information make that completion indistinguishable at the visit. Thus one can use both paths for two unseen endpoints, the corresponding singleton for one, and the cheaper singleton for zero. Those purchases minimize the immediate costs given the visited prefix and preserve its set of observed classes. For a lower bound the actual realized visit order of any hard-correct controller can therefore be charged these prices. The menu depends only on already observed classes and can be selected before the gate is known.

The productive rows, those first observing at least one class, form a forest spanning the incident live vertices. Each tree starts at one packed seed and gains one new vertex per subsequent productive row. The controller returns one file on every live row and an additional file per seed. Conversely any such spanning forest without isolated vertices and with a designated seed edge in each tree can be realized on the given live mask by a fixed visit order. Place the seeds first, expand each tree, and then place all other rows. The fixed order and the rule above remain hard-correct on every mask.

Relative to the baseline of one cheapest singleton on every live edge plus one singleton per incident live class, savings are

Σ (m_e over productive edges) + Σ (d_e over seed edges).

A one-new-endpoint purchase saves (m_e) against the baseline. A seed saves (m_e+d_e). Dead bytes add a fixed amount for the mask.

## Packing175 prices and controller

| Edge type | (m_e) | (d_e) |
|---|---:|---:|
| AC | 330 | 187 |
| BC | 380 | 193 |
| AD | 330 | 187 |
| BD | 331 | 187 |

Whenever a live edge links two forest trees, adding it and keeping only the higher-bonus seed improves savings by at least (330-193). Hence a wire optimum uses one tree per live component. Within each component the sum of maximum spanning tree weight for (m) and maximum seed bonus is an upper bound on savings. Both terms are attained together. If BC is present its edge is maximum weight and maximum bonus, and a maximum spanning tree can contain it by the cut property. With no BC the seed bonuses are all equal.

Maintain the observed vertex set and the unvisited rows. When an unvisited row has exactly one observed endpoint, visit one such row of maximum (m). If none remains, visit a maximum-(m) unvisited row with both endpoints unseen to look for a seed. Defer rows with both endpoints observed until the end. Discard each dead row after its visit. When the frontier is exhausted there is no live link between seen and unseen vertices. Each successful seed therefore starts a fresh live component, and is a maximum-(m) edge in that component. That seed has a maximum bonus for these prices. The highest-weight live frontier edges are visited in Prim order, since dead edges merely disappear and reveal no vertices. The forest in each component is a maximum spanning tree. This gives one seed per component, minimizing returned files, and attains the byte bound simultaneously.

## Boundary for other prices

The same proof gives a sufficient condition for class-constant singleton prices and packed prices in the stated interval. It suffices that min(m_e) ≥ max(d_e) and that (d) is nondecreasing with (m), with seed ties at equal (m) resolved by maximum (d). The forest expression also gives an instance-specific criterion. The record optimum permits one seed per component. A simultaneous optimum for a given mask exists exactly when maximum forest savings can be attained by one seeded tree per live component. That criterion alone gives no online controller across masks.

For a counterexample take the all-live four-edge path with successive vertex prices (10,10,1,10,10) and edge packed prices (11,10,10,11). These respect the stated interval. The baseline is (22+41=63). One seed and the full path give maximum savings (22+9=31), costing 32 bytes and returning five files. Seed both end edges and omit one interior edge from the productive forest. This saves (21+18=39), costing 24 bytes and returning six files. Explicitly visit the end edges first, then the interiors. Each interior can return the price-1 endpoint, which is first observed on the earlier of those visits. Thus even on this one mask no controller can attain both optima.
