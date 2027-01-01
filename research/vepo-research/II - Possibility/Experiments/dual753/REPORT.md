# Both leading layers verified by two different arithmetic representations

Revision 6bbd9a66e65a51db834119f439d9d7b1b2f26ed1f6523e5fdef4352ecf08b9fb, deduce752 ec8fc3f5116730b2993a907db75827c20e71e31f7440539590308dfb6c28e294. One uniform policy now completes all 26 source inputs. This is an exact bounded static query about the nearest and first additional layer, with 24 historical inputs from overlapping windows and two constructed examples. No behavioral claim. Uniform uses 169967 diagram nodes cumulatively (maximum 17582 per input), 5609688 propagation charges during unit learning and 7366774 during subsequent reduction, plus separate nearest solves and construction. It uses actual payment prices, common cost extraction and rational series normalization. The new check below uses both local threshold wiring and an integer-GCD diagram. Its seven cases all match, most importantly (16,0) 5 with 3840 nearest outputs and 1308206768 next at cost 14, using 76516 nodes. It shares the model, component optimizer, unit deductions, signed reduction and order heuristic. It independently checks the arithmetic and alternative charge encoding only.

## Two exact grades

After learning units use the local counter and excess encoding of credit749. Carry two integer diagrams. Before the visible phase these give disjoint indicators of minimum excess exactly zero and exactly one. Both zero includes infeasibility and excess above one. Begin each Boolean factor at grade zero. For independent eliminated choices multiply by truncated convolution (a,b)(c,d)=(ac,ad+bc). A nonnegative unary fee shifts the grades. For hidden alternatives combine by Boolean OR separately then clear the high indicator wherever the low succeeds. Thus every surviving residual cost has exactly one grade, even with multiple hidden witnesses. After the last hidden variable simply add disjoint visible cases componentwise, without suppressing the high term. Every free visible bit doubles the result, every free unpriced hidden bit leaves it unchanged. As Sol observed, leaving both indicators set for the same outcome double-counts. This specializes [graded counting](https://escholarship.org/content/qt6484j1kw/qt6484j1kw.pdf?v=lg#page=165) to a two-term [algebraic count](https://arxiv.org/abs/1211.4475) after minimum over the physical aliases.

The dual check creates 345226 nodes in seven cases with 965506 apply operations, maximum 123467 nodes on (8,0) 0. Also 400 exhaustive grids and 881 effects within budget. Direct runs archived, replay bash "$E/replay.sh". Next test whether one can rank using these truncated pairs even in the singular case where conditional grade zero vanishes, and reconstruct physical repairs in either layer.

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

Evidence 86edd56413d08758abb628cb6b564bd1be72412a9d486f08fa474e77b0b4e99d.
