# A hidden edge deletion with one comparable exposed pair

Choose any mixed target word w and any two distinct labels a and b occurring in it. The construction uses exactly the labels of w as exposed sites. It prints two finite DAGs which agree on visible reachability. The only strict exposed reach is from a to b. The second graph omits one edge between hidden vertices.

* For every old input word over that interface of length at least two, **raw winner IDs differ exactly at counts proportional to w**. The empty and singleton inputs give no raw pick.
* Ordered maximal lists and the winners on those lists agree for every old input word. Both a and b would have to survive to preserve proportionality. The long route prevents this.
* For any source policy, agreement on all its parentless continuations is equivalent to the absence of a direct match for w. A direct match requires a mixed raw source word and an injective naming on its occurring symbols producing proportional counts.
* The identity assignment on w separates for any target parent allowance. If w is a mixed projected target image, the whole target policy fails universal agreement on this pair for every positive allowance. This last statement requires only one such image.

## Try a two-to-one target

```lean
import BridgePrint
open Envelope Envelope.HistoryBridge
#eval emit [0,0,1] 0 1 true
#eval emit [0,0,1] 0 1 false
#check result
#check view
#check reduced
#check projected
```

For length L the center has cost L(L+1) on w. Extend the [spines](HISTORYDAG.md) to depth L(L+1)+1 and add a route of this length from a to b. It does not undercut a direct terminal distance. Remove the exit to the center from the spine of **b**. Removing the corresponding exit on a would leave a detour via b. In the example the route has length thirteen. The center wins a tie at twelve before deletion and a later ID wins at twelve afterward.

BridgeTriangle and BridgeSheet check the triangle condition and absence of mutual reach between different exposed labels. BridgeSpine invokes the metric realization theorem to handle all the new intermediate vertices. BridgeCut proves exact deletion. BridgeView and BridgeDetect establish the observation claims. BridgePrint identifies the printed graphs with the proof objects.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBridge.result
python3.13 -B research/lean/historybridge_controls.py
```

The fixture supplies acquired labels for a modeled graph. These are mathematical counterexamples, with no assertion that chosen ID orderings can be generated in a repository. The result concerns the direct-match branches of the [parent table](HISTORYDIRECT.md).
