# A live checked peer changed the original view's later retention

The same checked view successfully read early, large and late directories before each trial. The 35-byte late tree was readable but uncached in every trial. All peers opened the same pinned Delta with empty overlays. The original view then made one failed read while the exact late tree was held, and read the exact late bytes and executable mode twice after the tree was restored.

| Peer during the hold | Peer root payload and buffer capacity | Original view's retained descendants after restoration | Object acquisitions for two restored reads |
|---|---:|---:|---:|
| Same repository, live | 95 / 4,623,035 bytes | 2 | 2, 1 |
| Same repository, opened then dropped | 95 / 4,623,035 bytes before drop | 1 | 2, 2 |
| Separate repository, live | 95 / 208 bytes | 1 | 2, 2 |

Opening each peer required two object acquisitions and left its descendant cache empty. The three originals started with one retained descendant and 508 bytes of descendant capacity. The live-peer lane admitted the late tree after the one failed lookup and restoration, reaching 698 bytes and two entries. The other originals stayed at one entry. The cached early leaf remained readable with one acquisition. Only the exact late directory object was held. Its leaf blob remained available on disk.

The measured peer root owns its decoded allocation. The pinned gix source acquires the commit and root in order and returns the commit's allocation for reuse. The result is consistent with one large buffer staying attached to the live peer's root while the failed read through the original view consumes the other available buffer. Dropping the peer can return its allocation to the shared pool. The fixture measures root and descendant capacities, exact leaf receipts and acquisition counts. It does not inspect the freelist directly or measure process memory.

Exact test revision `ad13f0d8d983c40d80612f1b708c9aa2a88bd46ad3ce31e1c9425ec911fc1ad0` preserved the five original buffer-history lanes and appended the three peer controls. Its configured formatting, all-target Clippy and one selected native test passed, with 38 direct tests filtered out. Luna independently reconciled the saved test, the terminal log and its checksum. An outer zsh wrapper failed after Vepo exited zero because the wrapper assigned to its readonly `status` variable. The successor corrected the wrapper. The configured gate also recorded a host Cargo.lock advisory. Scope is one loose-object Git fixture and the pinned gix implementation. [Preregistered test](PLAN.md) · [First gate checksum](evidence/CONFIGURED-SHA256) · [Wrapper record](evidence/WRAPPER.md)

## A second outage confirms the effect on fresh leaf reads

Exact successor `9bf4d7d5dc075fbcf8b8cf8dcdc071f998451f41cf8e2b4575a50f5f4e5e2310` repeated all 42 earlier recorded phases without changes. It then withheld the same late tree after both restored reads, with the executable blob still present.

| Peer during the second hold | Original view's late leaf | Fresh view after restoring the tree |
|---|---|---|
| Same repository, live | Exact executable leaf, 1 attempt and 1 acquisition | Exact executable leaf, 2 acquisitions |
| Same repository, dropped | Missing exact tree, 1 attempt and 0 acquisitions | Exact executable leaf, 2 acquisitions |
| Separate repository, live | Missing exact tree, 1 attempt and 0 acquisitions | Exact executable leaf, 2 acquisitions |

Every original view still read its retained early leaf. The added checks kept the peer lifetime fixed through the second hold and verified restoration from a new repository handle in each lane. These are observations of overlapping direct checked-view lifetimes and repeated controlled source loss. The test does not arrange this overlap in the ordinary CLI parser.

The successor's configured formatting, all-target Clippy and single scoped native test passed, with 38 direct tests filtered out. The repaired launcher also exited zero. Luna independently checked the exact saved assertions, archived checksum and six outcomes from the second hold and fresh restorations. [Second hold plan](RESTORE-PLAN.md) · [Second gate checksum](evidence/REPEAT-SHA256)
