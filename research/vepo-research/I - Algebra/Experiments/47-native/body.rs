        // The first unread edge costs at least one step past a pending
        // vertex. Charge the other path too, even if it also uses a
        // shortcut. A fresh ID can win any tie, a revealed one only its
        // own. The incumbent itself can improve without changing the ID.
        let [left, right] = nearest.map(|d| d.saturating_add(1));
        let mut threats = Vec::new();
        let mut settled = |wa: usize, wb: usize| {
            let score = |x: usize, y: usize| wa.saturating_mul(x).saturating_add(wb.saturating_mul(y));
            let Some(best) = dist.iter().zip(&self.ids).map(|(&[x, y], id)| (score(x, y), id)).min() else {
                return false;
            };
            // Saturation can only prevent certification. In particular
            // a saturated incumbent fails this test.
            if best.0 >= score(left, right) {
                return false;
            }
            // Often even one shortcut would cost too much.
            if best.0 < wa.saturating_mul(left).min(wb.saturating_mul(right)) {
                return true;
            }
            for (n, &[x, y]) in dist.iter().enumerate() {
                let id = &self.ids[n];
                // Once the heads are fixed they cannot be common ancestors.
                if self.nodes[n].strict_ancestor && id != best.1
                    && (score(x.min(left), y.min(right)), id) < best
                {
                    threats.push(n);
                }
            }
            true
        };
        let wa = self.nodes[*a].occurrences;
        let wb = self.nodes[*b].occurrences;
        settled(wa, wb) && (!two_heads || wa == wb || settled(1, 1))
            && (threats.is_empty() || self.reach_all_exits(pending, &threats))
    }

    // An unread path back to a rival that already reaches every exit
    // would create a cycle. Propagate only proved reachability. Discovery
    // order need not be topological, so a fixed pass budget may leave
    // some bits missing. In that case continue reading as usual.
    fn reach_all_exits(&self, pending: usize, rivals: &[usize]) -> bool {
        if self.nodes.len() - pending > u64::BITS as usize {
            return false;
        }
        let mut reach = vec![0u64; self.nodes.len()];
        let mut all = 0;
        for (i, mask) in reach[pending..].iter_mut().enumerate() {
            *mask = 1u64 << i;
            all |= *mask;
        }
        for _ in 0..3 {
            for n in (0..pending).rev() {
                for &p in &self.nodes[n].parents {
                    reach[n] |= reach[p];
                }
            }
            if rivals.iter().all(|&n| reach[n] == all) {
                return true;
            }
        }
        false
    }

