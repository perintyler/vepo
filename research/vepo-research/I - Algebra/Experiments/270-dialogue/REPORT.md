# The exact cost of a conversation

Take a batch of independent STAGGER problems with arbitrary private route prices on each side. Require optimal choices coordinatewise, with each author outputting its own routes. Allow any deterministic binary protocol whose next speaker and termination are functions of the public transcript. Count worst-case bits without free timing or message-length information.

For each diameter D put N(D)=1 if D≤1 and D+1 otherwise. The minimum number of leaves is the product P of N(D) across jobs. The minimum depth is ceil(log₂ P). **Two messages achieve both simultaneously.**

## A fractional lower bound

On one D≥2 restrict to the two endpoint routes per side with prices after offsets (u,0) and (v,0) for u,v in 0..D. Other routes are prohibitively expensive. The costs of 00,01,10,11 are u+v,u,v,D. Strictly above the diagonal the sole answer is 01, strictly below it is 10.

Every transcript leaf is a rectangle since fixing the transcript constrains each private input separately. A rectangle with local output functions containing cells of both strict signs has cross corners requiring 00 and 11. These are possible only at (0,0) and (D,D), respectively. An extra interior row or column then conflicts with the forced endpoint answers. Thus every valid rectangle is on one weak side of the diagonal or inside the endpoint square.

Give half a unit to each directed adjacent pair and to each of (0,0) and (D,D). Total mass D+1. Each valid rectangle has mass at most one. The endpoint square contains only the two weighted diagonal cells. On a weak side all rows are separated from all columns by a cut t, allowing only the adjacent pairs incident to t and at most one such pair at an endpoint cut, where one weighted diagonal cell can also occur.

Multiply these measures across jobs, fixing trivial jobs. In each coordinate the projections of a valid batch rectangle admit local answer functions. Choose one representative full local input for each projected input independently on each side. All combinations lie in the leaf. The leaf is contained in the product of these valid projected rectangles and therefore has mass at most one. This proves both lower bounds, even if a leaf gives different outputs on different local inputs. Sol dialogue270 independently obtained a tensor rank proof and a many-turn search protocol.

## Prefix compiler

For D≥2 use the staggered signals floor(u/2) and ceil(v/2) where now u and v are the two local increases from STAGGER. The left signal groups consecutive increases in pairs with a final singleton D when D is even. The right author can return one bit per pair indicating who pays. On a singleton the right always pays, since its signal cannot exceed the left signal. Trivial jobs need no bits.

Group the tuples of left signals by the number k of paired entries. Each requires 2^k reply strings. Their total width is P by distributivity. Put them in decreasing k order in a binary address space of size 2^L where L = ceil(log₂ P). Every block starts on a multiple of its width. Send only the first L−k bits of its address. These prefixes are disjoint, and the reply supplies the remaining k bits. Every address in use is attainable by independently realizing the required local increases at the endpoints. Both parties can precompute the count of suffixes with k pairs by multiplying the polynomials s+pz for singleton and pair counts s,p. Rank or unrank within each class in lexicographic order by suffix counts. The table takes quadratic integer operations and space in batch length, with no enumeration of tuples. The decoder accepts the complete prefix, whose end is distinguishable by prefix membership alone.

## Evidence

Run python3.13 -B -m unittest test_dialogue. Through D=5 the oracle decided all nonempty subset rectangles via local output assignments and optimized leaves and depth independently over 40,868 binary splits. The maxima of the fractional mass respected the bound. Four small batches exercised all 9,60,27,36 attainable transcripts respectively and matched the optima. A 100-job D=2 code has depth 159 versus 200 separate bits. Its test round-trips one mixed prefix.

The two Git windows in 264 mode zero need exactly three bits under arbitrary integer private prices. All eight transcripts occurred in each orientation, with optimal route choices on 64 targeted and 256 seeded inputs per orientation. In this model two messages save two bits against optimal simultaneous disclosure and five against sending both route indices. No claim about latency follows. General interactions of larger min-plus width remain open here.

Sun Dec 20 03:30:42 UTC 2026 parent 6e78d1b8dc21671d3dfc95d87379a723c082c368ddf043ebcdda344d4f189d7f new 43a18b2360f84ed81ab97c666a3304eafbaccb027adbb1c9f00ea34b6495c0f7 op 3562. Clean CLI MCP 2bb27f6. Verified 733 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 756 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol dialogue270 supplied a separate tensor rank proof. panel.py reads 264. Next recognize these interactions without materializing the matrix.

## Relation to prior work, including the preceding STAGGER experiment

The two-term model is the integer case of [Barvinok rank at most two](https://arxiv.org/abs/math/0312114) studied by Develin, Santos and Sturmfels. The width notion and convex-hull interpretation are existing mathematics. STAGGER uses its clipped scalar form to derive exact simultaneous communication with integer ties. Our lower bound uses the rectangle dual idea in [Jain and Klauck's partition bound](https://arxiv.org/pdf/0910.4266#page=3). Here each rectangle admits two local output functions, so a constant answer requirement would be too strong. The explicit packing and its matching two-message code concern these particular local answers and objective. No general direct product claim or claim of priority.

Evidence manifest SHA-256 74473ae46af7b608bb57b5778d97be06135ca440413ca00575df9dd6d05d9b06.
