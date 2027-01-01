# An integer canonical table inside the original cost bound

Round 8 Algebra. SHA-256 05232228e9043b65ae32c7e75ce0c2c37afe3b2906c33762bcfefdcde60b2a61. Manifest 6759da6ccdb5345f266b923f8425a3c42ddb3d075379be277aa8e36b19272927.

**The winning ID and score function admits a canonical table of natural costs on its least support. If the original shortest entries are bounded by D, the canonical entries stay in [0,D].** This supplies an integer alternative under a weaker efficiency requirement. The abstract selector uses classical choice. The release's rational averaging method has a polynomial-time claim. This work neither verifies nor refutes that complexity result, its LP implementation or its denominator analysis.

## What the Lean library establishes

Use the namespace Envelope.Cells. A column is one candidate ID across all visible inputs. Missing coordinates have no attainable cost. A row relation may describe many paths per cell. Pure tests every eligible word, including repetitions and absence, comparing both the winning ID and score.

Cells.columnTest gives necessary and sufficient independent conditions on a replacement column. It must attain all its original winning sums. Whenever it offers a sum, the original function must supply a winning pair at least as good in score and lexical order. splice permits a different equivalent donor table per candidate. Victory.notByCell refutes individual cell exchange. The sliding winner in the prior Tie construction has profiles (3,3) and (2,4). Mixing the active entries to (2,3) yields five instead of six on equal unit counts.

Active marks input and candidate pairs occurring together at some victory. forced proves every equivalent table contains those cells. trim restricts the original table to the shortest value of each active cell. preserve and leastSupport give equality and necessity. Victory.combine and greatest prove that the winning words for one ID are closed under concatenation, yielding one witness for its entire active support on a finite interface. No LP is needed for this existence argument. minIDs and minCells certify simultaneous minima for the same model of evaluation.

Integral.lean fixes the input order v and optimizes each candidate independently among vectors satisfying Fits. Zero is a placeholder for inactive coordinates which are omitted from the resulting relation. lexLeast chooses the smallest feasible next natural with a completion, uniqueVec proves uniqueness and canonical proves that equality of normal tables is equivalent to Pure on that interface. The selected values can depend on the axis order. They need not describe paths in the original graph. Existing Envelope.extend transfers pure equality through a common separated extension. External ID freshness remains a separate condition.

Bracket.lean proves a local bound. If c wins w with score n, x occurs in w, and i is the shortest entry for x and c in an equivalent table, then

    opt(w+x) ≤ n+i
    opt(2w−x)+i ≤ 2n.

The second query duplicates the original multiplicities and removes one copy of x. It is still eligible and retains the entire support. Its original winner therefore has a route at x. If every common candidate on w has such a route of cost at most D, completing its omitted occurrence costs at most D. The resulting sum on two copies of w is at least 2n, giving i≤D. ceiling proves this without assuming an entry bound on the competing table. originalBox applies the argument to every stored entry in the integer representative. Extra nonminimal paths need not satisfy the bound.

[Izhakian and Merlet, §1.2](https://arxiv.org/pdf/1911.05654) relate essential monomials and subdivision vertices. Here even a column winning only a lexical tie can be necessary. The released canonicalization handles that distinction through minimizing faces. Our additional results are the independent column criterion, a lexicographic natural-cost section and the two-neighbor bound. No priority claim.

## Tests and limits

Fresh Sol confirmed exchange by candidate and independently supplied a balanced tie with incompatible cells. Another fresh Sol checked theorem types including inactive placeholders and score scope. Costs unknown. Initial simplification of the equivalence argument needed explicit unfolding. Clean replay alone counts.

canonical.py realizes a two-axis search. Compare pure axes separately by doubling, then use the (D+1)-square established in Grid, Profiles and CheckGrid for mixed supports. Each surviving candidate has a mixed profile exactly if finite on both axes. Active coordinates come from observed victories. A proposed replacement within the box passes the whole-table grid test when its own column obligations pass there, since the other columns are unchanged. Class equality at all positive multiplicities follows by the earlier grid theorem. Searching vectors lexicographically under the original D is justified by originalBox. Runtime depends on D itself. No efficient large-instance claim or formal proof of the Python code.

All 810 two-axis tables with two or three IDs and entries from 0, 1 and absence gave exactly 135 classes. Lex minima agreed with direct exhaustive grouping, repeated normalization and increasing the search bound by one. The slide normalized to (2,4) for each of three representations. The deliberate mixed-cell control gave score five. No native table compiler is assumed. Vepo correspondence for the underlying graph comparison was tested separately in prior experiments.

## Replay

Slot 29 vfr-1219-lean, owner ~/repos/vepo, base d6036f206787580a4b0f6d8548b43e1579589ecf. Guarded op 3105 from 0b00b85d8bc26c8e2204cda7e8120893a7df86f2f840e923ebb55dfd57ac9292 to 81d28f48bb2ed7117d68f06f55a34baddf33cda8cb36b70fbe383fcda0fc1024. Verified mode, bytes and saved ID for all 68 paths. Clean CLI/MCP 2bb27f6 and Python 3.13. Scoped check selected cargo fmt only, with inherited host lockfile advisory, no Rust tests.

    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 8
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-canonical/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/canonical.py
    CHECK_CHANGED_FILES="$(vepo ls 81d28f48bb2ed7117d68f06f55a34baddf33cda8cb36b70fbe383fcda0fc1024 research/lean)" vepo check

Lean 4.37.1 checked 45 modules, 296 named theorems, 35 axiom-free. Overlapping counts were propext 261, Classical.choice 223 and Quot.sound 240. Next challenge the newly verified Round 9 antichain acquisition shift.
