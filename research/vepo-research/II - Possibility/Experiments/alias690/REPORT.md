# Removing existential search from ideal repair recognition

Private 3e3e846784b1b4a8a987abbfae4c445c8e73196b9bef251f3abbc77da6ee610f. For any 16→0 physical input satisfying B, a 512-clause guard decides whether its source image yields exactly the three ideal unpriced edit sets of query 5. On acceptance write fixed values on 28 coordinates to obtain a shared old witness and apply the three fixed masks. This result extends over all representations, including inputs outside the 515-bit cube. It assumes access to a B representative.

## Compiling and checking the rewrite

Let Q contain the 4057 common rows of prefix687 plus its three visible conditions encoded in CNF. A full witness exists exactly when a Q model has the given image by prefix687 and splice689. Set each coordinate propagated in Q to its forced value and check Q and image preservation. To generate a physical guard substitute the pins in Q. For each observation with an overwritten false literal require initial inactivity. For each overwritten true literal require that activity after rewriting implies that literal initially held. Together these preserve the exact image, including observations with several pins.

This test is sound by construction. To certify completeness use two copies B(x),Q(y) linked only by equal activity. Each rewritten clause on x follows by propagation, residual inclusion or packed refutation. The first pass used 317 pins. Refute an opposite sign in these paired clauses to omit every pin already known on x. The 28 remaining pass again. For a smaller guard remove duplicates and base clauses, then delete batches of clauses refuted by the retained ones without relying on other simultaneous deletions. Recheck the removed rows. From 1430 additional rows this yields 512 containing 1326 literals. Compilation from Q charged 376752 propagation scans and 1463640 packed literal-lane charges. This excludes Q discovery and proof.

## Sharpness and scope

All 28 coordinates are necessary in the support of any transformation to common optimal witnesses, even conditional ones. Q forces each value. Necessary690 produces 18 accepted inputs collectively disagreeing with every one of these pins, and directly solves their paired frontiers. Searching within just the anchor image missed four. On each accepted input this overwrite also uniquely minimizes changes to reach a common witness. The guard itself need not be minimal. For these 18 positives the 1326 literal upper bound for guard inspection compares to over 68000 scan charges each in the direct paired solver, excluding base checks, mask application and materialization. These are different operations and the compiled test answers a fixed recognition question. No runtime result.

Sol supplied two obstructions for the observation a∧b. With Q requiring a∨b and x=00, setting only forced values does nothing. With Q requiring a and x=01, the overwrite activates the observation. Both have an alias 10. Completeness with supplied pins is coNP-complete. A bad equal-image pair is a polynomial witness. Given F, use Q=u∨v on fresh variables, no observations, B consisting of u∨v∨C for each C in F. With no pins the test misses a B input exactly when F is satisfiable. This specializes [Boolean synthesis](https://arxiv.org/pdf/2103.05550) to closest common repair witnesses.

Replay bash "$E/replay.sh" from the Slot with E here. Prior splice689 730300b2d788838ae60eea1480cbaceee02e4438b8e15f82a9343d276d127bf9. Next synthesize the test on activity vectors alone.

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

Evidence 138b4466e62730e873803b626da3e7ccd7cd372884072e3087f028c3eae09dc9.
