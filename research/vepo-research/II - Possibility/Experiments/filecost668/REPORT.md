# Visible edit costs for exact caller lifts

Private b67095d60acc3636380260fec820e5e5c26e77436de3854e1f4a996e1e128cfb. Use the same 24 cases needing changes from exactlift666, 22 distinct interval and model pairs. Rebuild nonempty labelled source chunks with reach and guard literals. Charge one per changed attached file and the lengths of all labelled occurrences whose activity changes. The latter is a particular byte objective, distinct from text edit distance. Minimize (files, bytes, physical flips) and separately (bytes, files, physical flips). Compare each with its best visible pair across every Hamming optimum.

## Results

All 48 solves completed. Eight inputs differ between orders, including five related 8→0 cases. The expected strict improvement in **path count** over the best Hamming optimum failed everywhere. A strict improvement in changed bytes over every Hamming optimum occurs on three inputs.

| Pair, query | Best bytes at minimum flips, shown as files / bytes / bits | Bytes first | Files first |
|---|---|---|---|
| 96→80, 7 | 6 / 17775 / 9 | 6 / 17272 / 11 | 6 / 17272 / 11 |
| 80→64, 7 | 12 / 18303 / 59 | 14 / 18271 / 61 | 12 / 18303 / 59 |
| 16→0, 5 | 11 / 2188 / 14 | 12 / 1953 / 17 | 10 / 2195 / 14 |

The largest distance example at 16→0 query 9 has 96 minimum flip selections. Both visible optima still have 117 flips. Choosing by files gives 50 paths and 24394 bytes, choosing by bytes gives 51 paths and 24214 bytes. All costs independently recomputed from changed labelled chunks. Materialized attached byte maps confirm the exact changed path sets for rank zero under both orders on all inputs. No parsing of mixed images or execution in this study.

## Argument

A positive cost flag per group of identical occurrence conditions on the same path pays their summed lengths. If the conjunction was initially true, any falsified input now implies the flag. Otherwise satisfying the conjunction implies the flag. Each flag implies its positive path flag. Clearing an unforced occurrence flag can only relax the path requirement and strictly reduces byte price. Clearing an unforced path flag strictly reduces path price. Thus every optimum pays exactly for its changed occurrences and paths and the completion flags are unique. Sol's example of two equal labelled strings on complementary guards shows why path price could misstate actual changed bytes. The pinned input builder checks stream injectivity and nonempty chunks, so equal path bytes imply identical active occurrences here. This argument is specific to those stream certificates.

Use integer radices strictly exceeding the maximum later price to embed both requested lexicographic orders into positive weights. Apply flip667's exact dependency closure and component recursion with forced costs summed. This is a weighted [partial MaxSAT](https://www.cs.toronto.edu/~fbacchus/Papers/DB_CP2011.pdf) encoding. At 16→0 query 5 each order uses 51 cached nodes and 4585 stored literal cells. The path flags can join otherwise independent components. Checked 640 exhaustive random order and tie comparisons. Of the 48 native-formula queries 46 have a unique solution and two have two. Next compile every nondominated joint price and determine whether scalar minimization misses any of them.

## Replay

Use bash "$E/replay.sh" from the pinned Slot with E here for cached controls. Add the digest-checked historical cache arguments /var/folders/cq/441hvfwj2c54ww_jhmhysrs40000gn/T/vepo-obligations.FZXRD4lG /var/folders/cq/441hvfwj2c54ww_jhmhysrs40000gn/T/vepo-search.WpjjlwOM for full regeneration of input.log and audit.log. The source reads are through the verified history347 cache containing the two saved source-manifest sets. Inputs flip667 evidence efaee3489e2a1b05351668d72573ab81fbd66a3dfa2d1af6e3508527e81ab2a4.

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

Evidence ec15cc278450e5c2fdcfd0b964ad7418ae5bd6e1938bd4a8837df56873686bc6.
