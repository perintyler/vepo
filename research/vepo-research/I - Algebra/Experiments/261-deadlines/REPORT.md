# Every route behind a Pareto value

PATHTRACE gives one witness. Counting its residual minimizers can miss histories whose cost only ties after restoring a constant. Instead accept all routes satisfying a rectangle of upper bounds on work and height. At a nondominated corner every accepted path attains both coordinates exactly.

## Deterministic reverse automaton

At a vertex require prefix work at most B, height at most H and file finishes at most individual deadlines. Pull back through a final edge of cost w on files M. Its finish must be at most the minimum of H and the deadlines on M. Subtract w from this minimum. Reject a negative result even on an empty job. Otherwise replace all deadlines on M by the result, leaving other deadlines and H unchanged. Subtract w from B. This is necessary and sufficient by substitution. At the source accept exactly when the zero state qualifies.

Reject violations of guaranteed prefix lower bounds. Clip B to the maximum possible prefix work. Omit H if implied by B or a height upper bound. Omit file deadlines implied by H, B or individual upper bounds. Memoize by vertex and residual constraints, preserving the identity of each incoming job. Each edge word has a unique reverse run. Accepted states form a DAG with one terminal accepting the empty prefix. Size can be exponential.

Sum prefix counts over accepted branches. For a particular query propagate suffix counts from its root. Each transition contributes the product of its suffix count and the child's prefix count to its original job. All combinations qualify because every suffix reaching that state induces the same admissible prefix language. This uses the counting case of [semiring path evaluation](https://cs.nyu.edu/~mohri/pub/jalc.pdf) on a graph constructed by pulling back deadlines. Sol ceil261_review checked the recurrence and counting including empty cases.

To prove a proposed frontier complete, order by strictly increasing work and decreasing span. Check that every listed corner accepts at least one route. Require no route with work below the first point or span below the last. For consecutive pairs (w,h),(u,g), exclude work ≤ u−1 with span ≤ h−1. These rectangles cover exactly the undominated gaps for integer objectives. Thus every listed point is attained exactly and no competing tradeoff was omitted.

## Evidence

Run python3.13 -B -m unittest test_deadlines. The OPSPAN graph family with all paths eligible gave 19,381 bounded queries and 58,010 brute paths. All counts and edge frequencies matched literal enumeration, including 327 nondominated corners with multiple histories.

On d6036f206787580a4b0f6d8548b43e1579589ecf every route has the first-parent support. Both encodings certified all eleven proposed corners and twelve empty rectangles, with identical edge counts. The total number of optimal routes is **21,384**. They all include the same 168 mandatory jobs, meaning the intersection across the entire portfolio.

| Work | Span | Routes | Jobs in union | Mandatory jobs |
| ---: | ---: | ---: | ---: | ---: |
|5758|4792|144|209|176|
|5764|4790|72|209|187|
|5766|4785|3456|225|174|
|5768|4782|144|207|182|
|5776|4775|3456|223|180|
|5790|4762|144|208|183|
|5798|4755|3456|224|181|
|5816|4752|3456|227|184|
|5822|4751|144|217|192|
|5830|4744|3456|233|190|
|5848|4741|3456|236|193|

The extended 19-label encoding needed 2,461 states and 3,754 transitions for the corners alone. Including the empty rectangles required 5,538 states, 8,578 visits and 44,079 retained deadline entries. Only 570 nonterminal states had accepting continuations. The real masks took 6,131 states, 9,595 visits and 102,630 retained deadline entries overall. These figures omit compilation, frequency accumulation and input extraction. No wall-clock estimate follows.

Next minimize the accepted language and identify windows in which independent teams can substitute any allowed segment without invalidating the global optimum.

Sun Dec 20 02:59:44 UTC 2026 parent d03e4ceb5da893cb1cc0159a81c39b21257708b10f8e2484bff430dcb9b78d23 new 541958bc29bc902a96b7bb0f6ee329a40d6195147e79ace4aefdd943bc73a4bb op 3548. Clean CLI MCP 2bb27f6. Verified 706 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 731 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol ceil261_review verified pullback and edge counts. panel.py reads the proposed values from 248-conditional/panel.txt. Next factor accepted route languages.

Evidence manifest SHA-256 b48ec1bcf19e1622a43ca5a67bbfec9935f458d4d9d1f01d498883994d78e477.
