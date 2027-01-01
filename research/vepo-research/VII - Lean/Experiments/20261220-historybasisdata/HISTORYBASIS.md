# Optimal Boolean tests for a finite history policy

An unknown policy Q is any set of allowed patterns. We want to know if agreement under Q guarantees agreement for every pattern in a fixed finite target list on every pair of bounded unit histories. By [the DAG theorem](HISTORYDAG.md) the same decision covers finite DAG pairs.

Each query chooses a pair of graphs. Its answer is a single bit giving **contextual agreement** under Q. This is an abstract interface. One native Vepo comparison does not supply this bit.

## Exact cost

Start from any equivalent list S where removing one item always destroys the implication to the target. Lean proves such a sublist exists. Every such list has the same length and that length is minimum among all equivalent lists. Given equivalence, the local check is precise. Every item must be mixed. After removing that item, no remaining item can [match it](HISTORYATOMIC.md).

For each item in S, issue its printed graph pair, taking the first symbol as owner. Reject as soon as a pair agrees. Accept if every pair is distinguished. This uses at most |S| answers.

Consider a correct adaptive tree on the positive input S. It must reject S with any one item removed. For a query to distinguish one such deletion, that item must be its only failing pattern in S. Thus each query on this accepting path accounts for at most one deletion. Every correct tree needs at least |S| calls there. This lower bound permits any fixed predicate on a pattern, with the reply universally quantified over Q. It requires the full list and its single deletions to be possible inputs.

## Try the plan

```lean
import BasisLaw
open Envelope Envelope.HistoryBasis Transcript
#check law
#check twoQuestions
#eval trace (fun _ => false) (plan [[0,0,1],[0,0,0,1]])
#eval readout (fun _ => true) (plan [[],[1],[2,2]])
```

Expect both patterns on the first trace and true on the second decision. The second needs no queries. The plan is executable given an answer function. Choosing a minimal list is existential here. The proof places no time bound on computing an agreement bit. The controls use finite policies, simulated agreement and graph walks on printed examples. The Vepo fixture supplies parent edges and lexical order. A reply containing both bits at once is outside the cost model.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBasis.law
python3.13 -B research/lean/historybasis_controls.py
```
