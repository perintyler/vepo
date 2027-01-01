# Exact raw length for one joint history call

For the [common-parent class](FORKDUAL.md), let N count distinct visible ports and let h bound the hidden endpoints, reserving a place for the invisible target i. Let M be the larger of N and the following number.

* Use h−1 if all ports precede i in lexical order.
* Use h otherwise.

**The minimum raw length is N+M** for a fixed deciding call under the hypotheses below. Repeated inputs are allowed in competing calls. The constructed word uses no repeats. The same lower bound holds for a question separating the model from every nonmember even with both scores. It follows from the distinct witnesses and long crossings in [FORKEXIT](FORKEXIT.md) and [FORKTOLL](FORKTOLL.md).

## Conditions

The exact price requires N≥3, h≥2 and an invisible rank j<i. All ports and i are below B. Old histories are unit parent DAGs, with every exposed path ending below T. Count all hidden endpoints including a reserved slot for i. The price theorem uses B+h−1≤T so there is room for its crossing witnesses. Smaller rank wins a tie. A question uses one fixed legal extension at ranks ≥T and one word of visible or fresh IDs, of length at least two. Receivers use the two winner IDs or absences and the ordered maximal list.

The construction works already for N≥2, h≥1, B≤T and no spare-rank assumption. The concrete checker only needs to count hidden destinations and reserve i. It also requires all old edge sources below T. The caller must verify these conditions, which are separate from computing the answer.

## Construction

Start with a fresh root. For each port x, a middle input points to x and a private helper. That helper points to the root and all ports except x. An upper input for x points directly to all ports except x, plus a private helper. Add M−N more upper inputs with all ports. Each upper helper points to the root and the start of a shared chain of M edges. The end of this chain points to every middle input.

Submit all middle inputs followed by all upper inputs. Ordered reduction keeps precisely the upper inputs. Accept if i wins both comparisons. The graph prints 2+2N+3M fresh rows. Comparable parents and arbitrary fan-in are allowed. Removing redundant edges can change distances.

The root costs two per input. Direct edges to i are forced by the middle inputs. Any smaller shared hidden parent ties or beats i on the upper list. For a visible crossing of length d to y, the middle input for y saves one, while the other middle inputs reach y in two via helpers. All upper inputs except the one omitting y save one each. The omitted one can reach y in d+1. Together they test the threshold M+1. The converse includes the costs of all fresh candidates, even the head of the shared chain which ties on the upper list.

## Replay and limits

```lean
import LadderFields
open Envelope
#check ForkLadder.price
#check ForkLadder.difference
#eval ForkLadder.report [(2,1),(3,1),(4,1)] (ForkLadder.packet [2,3,4] 10 1 5)
#eval ForkLadder.report (ForkToll.cross [2,3,4] 2 4 6 1 4) (ForkLadder.packet [2,3,4] 10 1 5)
```

The eight-position model picks 1 at total sixteen. The five-edge crossing changes the raw winner to 4 at fifteen. The maximal winner remains 1 at ten. If i=5 instead, seven positions suffice because 4 wins a tie. Each construction one position shorter misses the corresponding crossing.

`both` proves equivalence with pure-score agreement through M+1 for bounded unit rows. `classify` uses the DAG cover. `price` combines the abstract upper and lower bounds. `difference` witnesses why the earlier single scored-word lower bound still applies. The same raw score, winner and maximal list can accompany a different reduced winner. `sense` is noncomputable. The printed packet and `accept` are executable, with correctness in `check`.

```sh
python3.13 -B research/lean/library.py check Envelope.ForkLadder.difference
python3.13 -B research/lean/forkladder_controls.py
```

The fixture provides actual parent data and rank order. Additional branches, rank choice and winner evaluation are simulated. The theorem concerns the length of the submitted word. Row count, parent count, byte size, runtime and native realization remain separate questions.
