# A permutation pays for every possible failure count

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Same width157 stationary layered API. Require all row witnesses even for side-information comparisons. An instance is fixed before sampling, no bound against a storage adversary observing the coins. The layout and edit projections are known. Direct diagnostic witnesses are compulsory. This extends forecast159's whole-future game to simultaneous guesses along a chain of subsets. Closest ingredients are [instance complexity](https://doi.org/10.4230/LIPIcs.ITCS.2020.56) and [history-based guessing](https://citeseerx.ist.psu.edu/document?doi=e56ff36f96e6eeb467e0957920e6ec2ce657188a&repid=rep1&type=pdf).

## Exact randomized minimax

For n rows, F preemptions and L=n−F, write

    H = (n+1)/(F+1) − 1/binom(n,L).

Across arbitrary finite layouts, the smallest worst expected additive excess over the certificate is **L−H**, simultaneously for every F. No F input is needed. The maximum over F is n+1−2√(n+1)+O(1/√n) by minimizing x+(n+1)/x for x=F+1 and rounding (endpoints give zero). Contrast the proven deterministic n−log₂ log₂ n+O(1) at unrestricted width. The ratio can still approach two.

Take a single uniform row permutation. In each speculative fresh query choose an unresolved option on each layer conditional on current row validation. For each such option compute the last position of a future row editing it, with zero for no such editor. Choose minimum last position. This considers hypotheses that successively delete future rows from the presumed live set in visitation order. Fill resolved layers with known passing options. Handle preemption, original presence and cleanup as in forecast159. Future last positions can be precomputed in one pass over the permuted projection incidences. The prototype rescans, charging extra planning.

Call a live position good when among later positions all disabled rows precede all live rows. At this cut the nested guesses contain the actual live set, so if any genuinely outside option remains at a reached layer, a minimum-last option is genuinely outside. Every good position either stops at a distinct earlier failure or pays for one useful choice at every reached layer still needing one. For g good speculative live probes the residual bound on any layer still unresolved is ≤T−g. Fully resolved layers are dominated by the last remaining failure if any. If original is unwitnessed every speculative probe so far failed and the remaining completion fits too. If original present, finish private probes, including untouched row status. Exclude any first private completion from both speculative count and good credits, since it pays its own mandatory witness. As in forecast159, a prefix with p speculative live probes costs at most p−g extra even with early switching. That is at most L minus the good count of the full permutation.

Each binary status string with L ones is equally likely. At any prefix with i<L ones and j≤F zeros exactly one suffix scores here, starting with one then all its remaining zeros then ones. Summing prefix counts gives binom(n+1,L)−1. Thus expected good count is H. The same prefix count upper bounds the average overlap of **any** algorithm on the uniform intact clone family of middle158. Conditional on its coins, adaptive row identities and repeats cannot distinguish the remaining sets. At most one completion pays for a required label at each first visit. This proves the lower bound even with F known under the row-witness contract. Sol independently proved this obstruction and an equalizer when F is given. The simultaneous nested construction removes that information. Lean targets are the prefix count, conditional last-editor ordering and charging by unresolved layer. Width157's q−2 bound also continues to apply to the packed rule.

## Native test and separate replay

Vepo binary b617c102c754cc0fbef32deb6acfd5fa5ad96a3eb0ccc7239f01d3f78b4c66a6. Two private fixtures with 5 rows and 21 options, 25 private edits, one common original. 69 masks, 7935 native report destinations per fixture, 4 matching clients including all singleton and both full orders, rotating cold vector, 124 byte-verified withdrawals and restorations. Each fixture used 125 direct launches, 5278 requests, 26302 positions including controls.

| method | positions | calls | sent | received | planning passes | candidates |
|---|---:|---:|---:|---:|---:|---:|
| native vectors |7245|1449|536130|2147230|0|0|
| joint edit first |992|992|101184|359940|442|2180|
| packed |875|875|89250|316470|593|4748|
| forecast159 |875|875|89250|316470|593|4748|
| shuffled all future live |880|880|89760|318350|598|4645|

26 warm parses for each. Minimum total 834. Packed and deterministic forecasts chose identical probes everywhere. The seeded shuffle lost five overall. Candidate counts measure eligible list lengths, excluding forecast computation and individual membership tests. No timing claim.

After these runs, chain.py implemented minimum last editor. audit.py replayed all 120 permutations per snapshot from the first captured native singleton table, with independent requested positions and zero placeholder transport costs. All 869400 singleton comparisons passed, 105072 probes and 569376 candidates, mean total 875.6, confirming the predicted bound on every ordering. On each of five intact hidden sets it achieved exactly 6/5 expected excess, with 48 optimal orders and 24 each at one, two and three extra. It was not a native stream client in this run. Next test direct acquisition with reordered or larger incidence.

Python 3.13.12. Run python3.13 -B run.py "$OUT/new" "$(which vepo)" "$L" "$OUT/payload1.json" with bind61 helper L, repeat with fresh paths for payload2. Then python3.13 -B audit.py payload1.json payload2.json. All generated identities in test logs and payload metadata.
Evidence manifest SHA-256 620813493781ff6fa6c606008fb843c36c294b266708caf035f72f27c75acde9.
