    // Only for the two original sources in a readable, immutable DAG.
    // These rows are sufficient for this word's planner and repair queries.
    // No general claim about unqueried IDs or validation of older rows.
    fn pair_is_final(&self, pending: usize) -> bool {
        let [(_, a), (_, b)] = self.inputs.as_slice() else {
            return false;
        };
        const UNREACHED: usize = usize::MAX;
        let mut dist = vec![[UNREACHED; 2]; self.nodes.len()];
        let mut queue = VecDeque::new();
        for (row, source) in [*a, *b].into_iter().enumerate() {
            dist[source][row] = 0;
            queue.push_back(source);
            while let Some(n) = queue.pop_front() {
                for &p in &self.nodes[n].parents {
                    if dist[p][row] == UNREACHED {
                        dist[p][row] = dist[n][row] + 1;
                        queue.push_back(p);
                    }
                }
            }
        }

        // Known comparability persists. Otherwise a new path from one
        // input to the other must first leave via a pending vertex the
        // other cannot reach, or it would form a cycle.
        let two_heads = !self.nodes[*a].strict_ancestor && !self.nodes[*b].strict_ancestor;
        let mut nearest = [UNREACHED; 2];
        for &[x, y] in &dist[pending..] {
            if two_heads && (x == UNREACHED) != (y == UNREACHED) {
                return false;
            }
            nearest[0] = nearest[0].min(x);
            nearest[1] = nearest[1].min(y);
        }

        // A path using any unread edge costs at least the distance to
        // a pending vertex plus one. Prove the existence of a common
        // candidate strictly cheaper than either such contribution.
        // Strictness protects ID ties. Saturation can only cause fallback.
        let settled = |wa: usize, wb: usize| {
            let limit = wa.saturating_mul(nearest[0].saturating_add(1))
                .min(wb.saturating_mul(nearest[1].saturating_add(1)));
            dist.iter().any(|&[x, y]| {
                wa.saturating_mul(x).saturating_add(wb.saturating_mul(y)) < limit
            })
        };
        let wa = self.nodes[*a].occurrences;
        let wb = self.nodes[*b].occurrences;
        settled(wa, wb) && (!two_heads || wa == wb || settled(1, 1))
    }

