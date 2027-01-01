2026-12-19T18:57:39Z

# A ternary layer defeats a universally optimal policy

Consider a single layer with choices a, b and c and one word per choice. Give three rows one private edit each, on a, b and c respectively. A live row certifies its edited choice on any query. A preempted row supplies an independent private override before the direct traversal. Direct failure payloads and the common and private terminal payloads require witnesses. The choices and edit locations are known before the first probe. A certificate is a set of positions whose observations determine every singleton report under these rules.

Relabel the first queried row as the a row. There are two possible first moves.

- **Query its edited word a.** Let only the a row be live, let the original be missing, and let b pass and c fail. The first probe witnesses the missing original. It leaves b and c unresolved. Each needs an individual observation on the live row, since changing the gate for either choice changes its report without changing observations at other choices. Including the two overrides, the policy needs at least five positions. A four-position certificate probes b and c on the live row and each preempted row once. Probing b supplies the missing-original witness and probing c supplies the direct failure.
- **Query an unedited word, named b.** Let the a and b rows be live, let the c row be preempted, and let all choices and the original pass. The first probe supplies the common original report and confirms b. The policy still needs both private edited reports, the c row's override and an observation of c on a live row. The first probe and these four additional positions total five. A four-position certificate probes c on the a row, both edits on their own rows and the c row once. The first of these witnesses both c and the common original report. The b row's edit certifies b.

In the first snapshot the two overrides, the direct failure and the missing original each require a witness. In the second snapshot the override, the two private edited reports and the common report each require a witness. Thus four is optimal in both snapshots. Every deterministic first move loses on some fixed snapshot. For a randomized policy, any first move with positive probability also gives a fixed snapshot with positive probability of using more than its minimum certificate size.

The example uses one edit per row, full visibility of edited choices when a row is live, and stable outcomes. The possibility of private preemption makes the union of all rows' edit locations insufficient to tell which gates later queries will certify. The two cases show how probing an edited word can spend the missing-original witness before resolving a passing choice, while probing an unedited word can spend the common-report witness on a choice another live row already certifies.

Inference cost unknown. Paper proof.
