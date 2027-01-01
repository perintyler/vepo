# Planning after projection

Private c634b32fd499103a695fd3b978c57270a8ab356250b2ed8beff3fb3a635cae97. Same inputs, predicate and limits as radius756 (report c97d9c2a7a699e84bf05e7180f236d86b514a6fe28986772b7ff2a0bd186e857). Bash "$E/replay.sh" from this Slot for E pointing to this run. Direct runs and hashes retained.

For each visible label set satisfying the static requirements, charge the cheapest physical switch distance from the designated old state. Count distinct sets by excess above the attainable minimum through k. Synthesis of [bucket elimination](https://ics.uci.edu/~dechter/publications/bucket-elimination.pdf) and [project-join planning](https://arxiv.org/abs/2008.08748) with relative series. Retain the old diagram order and hidden computation, discover scopes by collecting reachable tests in each projected factor, run minimum degree again with all visible variables including free ones, and route each product by earliest surviving test in the new order. In particular a factor testing a then b must reach bucket b if b goes first. Choosing its root instead would omit its dependence on b.

Each such scope contains every possible dependency by induction on the diagram. Restrict at a nonroot test by rebuilding the earlier decisions over its two cofactors. Memoize both by normalized node and eliminated variable and restore the incoming scale, as flagged by Sol (REVIEW). Each bucket thus has every factor mentioning its variable. Earlier visible sums in different factors cover disjoint variables by single consumption, so multiplication combines independent assignments and branch addition combines disjoint visible choices. An empty bucket still combines two priced branches. The hidden minima have already been taken. Relative truncation holds as in radius756. Reordering can cost exponential work in restriction and induced width.

All ten targeted comparisons completed. Combined with radius756 this gives two extra flips for all 26 cases and four for the selected six. Newly resolved counts at exact distances follow.

* 8→0 case 0 at 6 gives 37,678,670,236,011. Creations fell from exceeding the 160k cap to 32,725. At two extra flips 81,742 became 27,943 despite an individual projected arity of 90.
* 16→0 case 5 at 15 gives 82,736,804,287,886 and at 17 gives 5,351,427,733,156,465,015,618. Creations were 102,762 and 112,866. At k=4, 24,708 hidden creations, maximum factor arity 43, 7,631 graph edges, 801 of 900 positions changed and 18,660 restriction calls.
* Constructed double k=4 went from 66,358 to 37,739 creations.

Six extra runs pinning channel 447 or 656 in both polarities recombined at every coefficient for all three recoveries. Same engine, separate runs. Exhaustive checks covered 400 small grids and 1,196 effects. This selected comparison measures cumulative nodes, with discovery charged separately in scope.log. No speed, full sweep at k=4, execution or correctness claims about builds. Next test actual supports inside the hidden phase on unrestricted totals.

Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, paths646/fix.log e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136, rescue645/native.log 257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc. Git pairs and file counts, 16→0 joins last two.

```
pair 96 80 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 51 63
pair 80 64 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 63 80
pair 64 48 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 d6a66552d3a40af452bba197cec284890bd8ccb9 80 80
pair 48 32 d6a66552d3a40af452bba197cec284890bd8ccb9 1837df17cdfa2d216028bc45863d659facb10549 80 87
pair 32 24 1837df17cdfa2d216028bc45863d659facb10549 551a7f51a598cfb1e99f026dfd95590e8cd4e543 87 88
pair 24 16 551a7f51a598cfb1e99f026dfd95590e8cd4e543 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 88 94
pair 16 8 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 94 169
pair 8 0 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 d6036f206787580a4b0f6d8548b43e1579589ecf 169 195

```

Evidence ea2167e9c6c6a087f55541a16c8e8ed879685f914b9838cf43872e193fde9f2a.
