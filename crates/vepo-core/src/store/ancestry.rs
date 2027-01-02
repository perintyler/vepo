//! Query-local ancestry for composition. The planner filters the inputs, but
//! repair scores the original list, and publication still records every parent.
//!
//! The reader opens only the parent rows it needs to certify its answer. The
//! full walk it replaced read every ancestor row, so it failed on an unreadable
//! row anywhere in history. Compose no longer notices such a row unless the
//! answer depends on it. Garbage collection still walks every reachable row.
use super::{DeltaId, HashId, StoreError, VepoStore};
use std::collections::{HashMap, VecDeque};

/// Read the immutable parent rows needed by many pair queries once per report.
/// Keep the memo local so subsequent reports cannot reuse rows across GC.
pub struct PairAncestry<'a> {
    statement: rusqlite::Statement<'a>,
    parents: HashMap<DeltaId, Vec<DeltaId>>,
}

pub enum PairBase {
    /// Identical revisions or one already includes the other.
    Comparable,
    /// Independent heads, possibly without a common ancestor.
    Independent(Option<DeltaId>),
}

impl VepoStore {
    pub fn pair_ancestry(&self) -> Result<PairAncestry<'_>, StoreError> {
        Ok(PairAncestry {
            statement: self
                .conn
                .prepare("SELECT parent_id FROM delta_parents WHERE delta_id = ?1")?,
            parents: HashMap::new(),
        })
    }
}

impl PairAncestry<'_> {
    fn parents_of(&mut self, id: &DeltaId) -> Result<Vec<DeltaId>, StoreError> {
        if let Some(parents) = self.parents.get(id) {
            return Ok(parents.clone());
        }
        let rows = self
            .statement
            .query_map([id.as_str()], |row| row.get::<_, String>(0).map(HashId))?;
        let parents = rows.collect::<Result<Vec<_>, _>>()?;
        self.parents.insert(id.clone(), parents.clone());
        Ok(parents)
    }

    /// Visit possible bases for independent pairs with the indexes of their
    /// strict descendants. Shortest paths to a minimum-distance common base
    /// must arrive via distinct children, or that child would score better.
    /// Keep only reverse edges and one fork's traversal, never a pair table.
    pub fn visit_forks(
        &mut self,
        heads: &[(usize, &DeltaId)],
        mut visit: impl FnMut(&DeltaId, &[usize]) -> Result<(), StoreError>,
    ) -> Result<(), StoreError> {
        use std::collections::HashSet;
        let mut refs = HashMap::<_, Vec<usize>>::new();
        for &(index, id) in heads {
            refs.entry(id).or_default().push(index);
        }
        if refs.len() < 2 {
            return Ok(());
        }
        let mut children = HashMap::<DeltaId, Vec<DeltaId>>::new();
        let mut pending: Vec<_> = refs.keys().map(|id| (*id).clone()).collect();
        let mut seen = HashSet::new();
        while let Some(child) = pending.pop() {
            if seen.insert(child.clone()) {
                for parent in self.parents_of(&child)? {
                    pending.push(parent.clone());
                    children.entry(parent).or_default().push(child.clone());
                }
            }
        }
        for (fork, branches) in children.iter().filter(|(_, c)| c.len() >= 2) {
            let mut descendants = Vec::new();
            let mut visited = HashSet::new();
            let mut stack: Vec<_> = branches.iter().collect();
            while let Some(id) = stack.pop() {
                if visited.insert(id) {
                    if let Some(rows) = refs.get(id) {
                        descendants.extend_from_slice(rows);
                    }
                    if let Some(next) = children.get(id) {
                        stack.extend(next);
                    }
                }
            }
            if descendants.len() >= 2 {
                descendants.sort_unstable();
                visit(fork, &descendants)?;
            }
        }
        Ok(())
    }

    /// Return only a single, non-self parent already observed during this
    /// report. Do not read beyond the traversal cutoff to populate a hint.
    pub fn cached_single_parent(&self, id: &DeltaId) -> Option<&DeltaId> {
        match self.parents.get(id)?.as_slice() {
            [p] if p != id => Some(p),
            _ => None,
        }
    }

    pub fn classify(&mut self, a: &DeltaId, b: &DeltaId) -> Result<PairBase, StoreError> {
        if a == b {
            return Ok(PairBase::Comparable);
        }
        // Use only rows already read by a traversal. Loading both eagerly
        // could surface an error beyond the walk's single-exit cutoff.
        if let (Some(left), Some(right)) = (self.parents.get(a), self.parents.get(b)) {
            match (left.as_slice(), right.as_slice()) {
                ([], []) => return Ok(PairBase::Independent(None)),
                // Every path from either head passes through this parent.
                // It scores two and any deeper common ancestor scores more.
                ([x], [y]) if x == y && x != a && x != b => {
                    return Ok(PairBase::Independent(Some(x.clone())));
                }
                _ => {}
            }
        }
        let graph = Ancestry::load([a, b].into_iter(), |id| self.parents_of(id))?;
        if graph.maximal().count() < 2 {
            Ok(PairBase::Comparable)
        } else {
            Ok(PairBase::Independent(graph.raw_base()))
        }
    }
}

#[derive(Default)]
struct Node {
    parents: Vec<usize>,
    strict_ancestor: bool,
    occurrences: usize,
}

#[derive(Default)]
pub(super) struct Ancestry {
    ids: Vec<DeltaId>,
    nodes: Vec<Node>,
    // Index in the input list and node number, in first-occurrence order.
    inputs: Vec<(usize, usize)>,
}

impl VepoStore {
    pub(super) fn ancestry<'a>(
        &self,
        ids: impl Iterator<Item = &'a DeltaId>,
    ) -> Result<Ancestry, StoreError> {
        let mut stmt = self
            .conn
            .prepare("SELECT parent_id FROM delta_parents WHERE delta_id = ?1")?;
        Ancestry::load(ids, |id| {
            let rows = stmt.query_map([id.as_str()], |row| row.get::<_, String>(0).map(HashId))?;
            Ok(rows.collect::<Result<Vec<_>, _>>()?)
        })
    }

    /// Minimize total shortest parent distance, counting repeated inputs.
    /// Ties use the full ID. This need not be a lowest common ancestor by reachability.
    pub fn find_lca_id(&self, ids: &[DeltaId]) -> Result<Option<DeltaId>, StoreError> {
        if ids.len() < 2 {
            return Ok(None);
        }
        if ids.iter().all(|id| id == &ids[0]) {
            return Ok(Some(ids[0].clone()));
        }
        let graph = self.ancestry(ids.iter())?;
        Ok(graph.raw_base())
    }
}

impl Ancestry {
    fn load<'a>(
        ids: impl Iterator<Item = &'a DeltaId>,
        mut parents: impl FnMut(&DeltaId) -> Result<Vec<DeltaId>, StoreError>,
    ) -> Result<Self, StoreError> {
        let mut graph = Self::default();
        let mut index = HashMap::new();
        let mut intern = |g: &mut Self, id: DeltaId| {
            *index.entry(id).or_insert_with_key(|key| {
                g.ids.push(key.clone());
                g.nodes.push(Node::default());
                g.ids.len() - 1
            })
        };
        for (i, id) in ids.enumerate() {
            let n = intern(&mut graph, id.clone());
            if graph.nodes[n].occurrences == 0 {
                graph.inputs.push((i, n));
            }
            graph.nodes[n].occurrences += 1;
        }
        // A single distinct input always fast-forwards or scores zero.
        if graph.inputs.len() > 1 {
            let mut child = 0;
            let mut layer_start = 0;
            let mut layer_end = graph.ids.len();
            let mut saw_root = false;
            let mut edges = 0usize;
            while child < graph.ids.len() {
                // With one pending node and no revealed root, all paths
                // must leave through it. A hidden edge back into this
                // prefix would form a cycle. Any deeper common ancestor
                // loses to the exit on every row, including repeated rows.
                if !saw_root && child + 1 == graph.ids.len() {
                    break;
                }
                for id in parents(&graph.ids[child])? {
                    let parent = intern(&mut graph, id);
                    // Every reached edge ends a nonempty path from an input.
                    // In a DAG that marks exactly the strict ancestors.
                    graph.nodes[parent].strict_ancestor = true;
                    graph.nodes[child].parents.push(parent);
                }
                edges += graph.nodes[child].parents.len();
                saw_root |= graph.nodes[child].parents.is_empty();
                child += 1;
                if !saw_root && child == layer_end {
                    let pending = graph.ids.len() - layer_end;
                    if pending > 1 && graph.shared_exits(layer_start, layer_end, pending) {
                        break;
                    }
                    layer_start = layer_end;
                    layer_end = graph.ids.len();
                }
                // Bound repeated certificate work by a geometric sum, even
                // for wide merges. Leave the cheap one-exit cut first.
                if graph.inputs.len() == 2
                    && child >= 2
                    && child.is_power_of_two()
                    && graph.ids.len() - child >= 2
                    && edges <= child.saturating_mul(4)
                    && graph.pair_is_final(child)
                {
                    break;
                }
            }
        }
        Ok(graph)
    }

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

        // The first unread edge costs at least one step past a pending
        // vertex. Charge the other path too, even if it also uses a
        // shortcut. A fresh ID can win any tie, a revealed one only its
        // own. The incumbent itself can improve without changing the ID.
        let [left, right] = nearest.map(|d| d.saturating_add(1));
        let mut threats = Vec::new();
        let mut settled = |wa: usize, wb: usize| {
            let score =
                |x: usize, y: usize| wa.saturating_mul(x).saturating_add(wb.saturating_mul(y));
            let Some(best) = dist
                .iter()
                .zip(&self.ids)
                .map(|(&[x, y], id)| (score(x, y), id))
                .min()
            else {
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
                if self.nodes[n].strict_ancestor
                    && id != best.1
                    && (score(x.min(left), y.min(right)), id) < best
                {
                    threats.push(n);
                }
            }
            true
        };
        let wa = self.nodes[*a].occurrences;
        let wb = self.nodes[*b].occurrences;
        settled(wa, wb)
            && (!two_heads || wa == wb || settled(1, 1))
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

    // Only the last BFS layer can point into the next. If each edge leaving
    // the prefix can be exchanged for an edge to any other exit at unit cost,
    // every source reaches all exits at the same distance. No root has been
    // seen, so every expanded vertex reaches all exits. As with a single exit,
    // hidden paths cannot return or improve a winner. Keep all exits for ties.
    fn shared_exits(&self, start: usize, end: usize, pending: usize) -> bool {
        self.nodes[start..end].iter().all(|node| {
            // delta_parents has a unique (child, parent) key.
            let count = node.parents.iter().filter(|&&p| p >= end).count();
            count == 0 || count == pending
        })
    }

    fn raw_base(&self) -> Option<DeltaId> {
        if let &[(_, n)] = self.inputs.as_slice() {
            return (self.nodes[n].occurrences >= 2).then(|| self.ids[n].clone());
        }
        self.closest(
            self.inputs
                .iter()
                .map(|&(_, n)| (n, self.nodes[n].occurrences)),
        )
    }

    pub(super) fn repair_base(&self, planned: Option<&DeltaId>) -> Option<DeltaId> {
        // Positive uniform scaling preserves the score order and all ties.
        if self.inputs.len() >= 2
            && self.inputs.iter().all(|&(_, n)| {
                !self.nodes[n].strict_ancestor
                    && self.nodes[n].occurrences == self.nodes[0].occurrences
            })
        {
            return planned.cloned();
        }
        self.raw_base()
    }

    pub(super) fn maximal(&self) -> impl Iterator<Item = (usize, usize)> + '_ {
        self.inputs
            .iter()
            .copied()
            .filter(|&(_, n)| !self.nodes[n].strict_ancestor)
    }

    pub(super) fn planner_base(&self) -> Option<DeltaId> {
        self.closest(self.maximal().map(|(_, n)| (n, 1)))
    }

    fn closest(&self, sources: impl Iterator<Item = (usize, usize)>) -> Option<DeltaId> {
        // Stream one BFS per distinct source. Reuse the visited array by
        // stamping each node with the number of the last search to reach it.
        let mut seen = vec![0; self.nodes.len()];
        let mut scores = vec![(0usize, 0usize); self.nodes.len()];
        let mut queue = VecDeque::new();
        let mut searches = 0;
        for (source, weight) in sources {
            searches += 1;
            seen[source] = searches;
            queue.push_back((source, 0));
            while let Some((n, distance)) = queue.pop_front() {
                scores[n].0 += 1;
                scores[n].1 += weight * distance;
                for &p in &self.nodes[n].parents {
                    if seen[p] != searches {
                        seen[p] = searches;
                        queue.push_back((p, distance + 1));
                    }
                }
            }
        }
        scores
            .iter()
            .zip(&self.ids)
            .filter(|((hits, _), _)| searches >= 2 && *hits == searches)
            .map(|((_, total), id)| (total, id))
            .min()
            .map(|(_, id)| id.clone())
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::collections::HashSet;

    #[test]
    fn radar_pair_cache_matches_separate_queries_in_both_orders() {
        let dir = tempfile::tempdir().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        store
            .conn
            .execute_batch(
                "CREATE TEMP TABLE delta_parents(delta_id TEXT, parent_id TEXT, ord INTEGER);
             INSERT INTO delta_parents VALUES
                ('b','a',0), ('c','a',0), ('d','b',0), ('d','c',1),
                ('e','c',0), ('e','b',1), ('f','e',0);",
            )
            .unwrap();
        let ids = ["a", "b", "c", "d", "e", "f", "unrelated"].map(|s| HashId(s.into()));
        let mut cache = store.pair_ancestry().unwrap();
        for a in &ids {
            for b in &ids {
                let comparable =
                    store.is_ancestor(a, b).unwrap() || store.is_ancestor(b, a).unwrap();
                match cache.classify(a, b).unwrap() {
                    PairBase::Comparable => assert!(comparable),
                    PairBase::Independent(base) => {
                        assert!(!comparable);
                        assert_eq!(base, store.find_lca_id(&[a.clone(), b.clone()]).unwrap());
                    }
                }
            }
        }
        assert_eq!(cache.parents.len(), ids.len());
    }

    #[test]
    fn radar_cached_siblings_and_roots_preserve_read_boundaries() {
        let dir = tempfile::tempdir().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        store
            .conn
            .execute_batch(
                "CREATE TEMP TABLE delta_parents(delta_id TEXT, parent_id TEXT, ord INTEGER);
             INSERT INTO delta_parents VALUES
                ('a','p',0), ('b','p',0), ('p',NULL,0), ('merge','p',0), ('merge','a',1);",
            )
            .unwrap();
        let [a, b, p, x, y, merge] = ["a", "b", "p", "x", "y", "merge"].map(|s| HashId(s.into()));
        let mut cache = store.pair_ancestry().unwrap();
        // Neither identity nor a single edge needs the unreadable parent row.
        assert!(matches!(
            cache.classify(&p, &p).unwrap(),
            PairBase::Comparable
        ));
        assert!(matches!(
            cache.classify(&a, &p).unwrap(),
            PairBase::Comparable
        ));
        for (left, right) in [(&a, &b), (&b, &a)] {
            assert!(matches!(
                cache.classify(left, right).unwrap(),
                PairBase::Independent(Some(id)) if id == p
            ));
        }
        for (left, right) in [(&x, &y), (&y, &x)] {
            assert!(matches!(
                cache.classify(left, right).unwrap(),
                PairBase::Independent(None)
            ));
        }
        assert!(!cache.parents.contains_key(&p));
        // Sharing one parent does not make a merge independent of its other parent.
        assert!(matches!(
            cache.classify(&merge, &a).unwrap(),
            PairBase::Comparable
        ));
        assert!(matches!(
            cache.classify(&a, &merge).unwrap(),
            PairBase::Comparable
        ));
        // Errors on required rows are still propagated, even after a failed lookup.
        assert!(cache.classify(&x, &p).is_err());
        assert!(cache.classify(&x, &p).is_err());
    }

    #[test]
    fn one_occurrence_can_change_the_strict_winner() {
        let dir = tempfile::tempdir().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        // Synthetic IDs let us control the graph independently of hashes.
        store
            .conn
            .execute_batch(
                "CREATE TEMP TABLE delta_parents(delta_id TEXT, parent_id TEXT, ord INTEGER)",
            )
            .unwrap();
        let ids = ["y", "x", "p", "q", "r"].map(|s| HashId(s.to_owned()));
        for (child, parent, ord) in [(1, 0, 0), (2, 1, 0), (3, 2, 0), (4, 3, 0), (4, 0, 1)] {
            store
                .conn
                .execute(
                    "INSERT INTO delta_parents (delta_id, parent_id, ord) VALUES (?1, ?2, ?3)",
                    rusqlite::params![ids[child].as_str(), ids[parent].as_str(), ord],
                )
                .unwrap();
        }
        let mut list = ids[1..].to_vec();
        assert_eq!(store.find_lca_id(&list).unwrap(), Some(ids[1].clone()));
        list.push(ids[4].clone());
        assert_eq!(store.find_lca_id(&list).unwrap(), Some(ids[0].clone()));
        assert_eq!(store.find_lca_id(&list[..1]).unwrap(), None);
        assert_eq!(store.find_lca_id(&list[3..]).unwrap(), Some(ids[4].clone()));
    }

    #[test]
    fn shared_suffix_needs_no_parent_queries_even_with_several_exits() {
        let [a, b, x, y] = ["a", "b", "x", "y"].map(|s| HashId(s.into()));
        for exits in [vec![x.clone()], vec![y.clone(), x.clone()]] {
            let graph = Ancestry::load([&a, &b, &a].into_iter(), |id| {
                assert!(id == &a || id == &b);
                Ok(exits.clone())
            })
            .unwrap();
            assert_eq!(graph.planner_base(), Some(x.clone()));
            assert_eq!(graph.raw_base(), Some(x.clone()));
        }
        // A known root may still be reachable from an unexpanded input.
        let graph = Ancestry::load([&a, &b].into_iter(), |id| {
            Ok(if id == &a { vec![] } else { vec![a.clone()] })
        })
        .unwrap();
        assert_eq!(graph.maximal().collect::<Vec<_>>(), vec![(1, 1)]);
        assert_eq!(graph.raw_base(), Some(a));
    }

    #[test]
    fn asymmetric_pair_can_stop_before_distinct_exits() {
        // A and B both reach X. Only A directly reaches Y. X and Y
        // disagree on which older exits are parents, defeating shared_exits.
        let [a, b, x, y, p, q] = ["a", "b", "x", "y", "p", "q"].map(|s| HashId(s.into()));
        let mut reads = 0;
        let graph = Ancestry::load([&a, &b].into_iter(), |id| {
            reads += 1;
            Ok(match id.as_str() {
                "a" => vec![x.clone(), y.clone()],
                "b" => vec![x.clone()],
                "x" => vec![p.clone(), q.clone()],
                "y" => vec![p.clone()],
                _ => panic!("read beyond the certified prefix"),
            })
        })
        .unwrap();
        assert_eq!(reads, 4);
        assert_eq!(graph.planner_base(), Some(x.clone()));
        assert_eq!(graph.raw_base(), Some(x));
    }

    #[test]
    fn a_distant_exit_can_still_change_the_weighted_winner() {
        let [a, b, c, u, r, v, z, w, p, q] =
            ["a", "b", "c", "u", "r", "v", "z", "w", "p", "q"].map(|s| HashId(s.into()));
        let run = |copies: usize| {
            let mut reads = 0;
            let list = std::iter::repeat_n(&a, copies).chain([&b]);
            let graph = Ancestry::load(list, |id| {
                reads += 1;
                Ok(match id.as_str() {
                    "a" => vec![c.clone(), u.clone(), r.clone()],
                    "b" | "c" => vec![v.clone()],
                    "v" => vec![z.clone()],
                    "z" => vec![w.clone()],
                    "w" => vec![p.clone(), q.clone()],
                    "p" => vec![u.clone()],
                    _ => vec![],
                })
            })
            .unwrap();
            (graph, reads)
        };
        let (equal, early) = run(1);
        assert_eq!(early, 8);
        assert_eq!(equal.planner_base(), Some(v.clone()));
        // At four copies u ties v on score and wins on its earlier ID.
        let (tied, later) = run(4);
        assert!(later > early);
        assert_eq!(tied.raw_base(), Some(u.clone()));
        let (weighted, late) = run(7);
        assert!(late > early);
        assert_eq!(weighted.planner_base(), Some(v));
        assert_eq!(weighted.raw_base(), Some(u));
    }

    #[test]
    fn repeated_input_cannot_use_a_shortcut_back_into_its_own_path() {
        let [a, b, u, v, w, c, d, e, p, q] =
            ["a", "b", "u", "v", "w", "c", "d", "e", "p", "q"].map(|s| HashId(s.into()));
        let mut reads = 0;
        let graph = Ancestry::load(std::iter::repeat_n(&a, 257).chain([&b]), |id| {
            reads += 1;
            Ok(match id.as_str() {
                "a" => vec![u.clone()],
                "b" => vec![v.clone()],
                "u" => vec![w.clone(), c.clone()],
                "v" => vec![w.clone()],
                "w" => vec![d.clone(), e.clone()],
                "c" => vec![d.clone()],
                "d" => vec![p.clone()],
                "e" => vec![q.clone()],
                _ => panic!("a shortcut to u would create a cycle"),
            })
        })
        .unwrap();
        assert_eq!(reads, 8);
        assert_eq!(graph.planner_base(), Some(w.clone()));
        assert_eq!(graph.raw_base(), Some(w));
    }

    #[test]
    fn exit_masks_only_claim_revealed_paths() {
        // The edge to an earlier-discovered node needs another pass.
        for width in [2, 64, 65] {
            let mut graph = Ancestry::default();
            graph.nodes.resize_with(3 + width, Node::default);
            graph.nodes[2].parents = vec![1];
            graph.nodes[1].parents = (3..3 + width).collect();
            assert_eq!(graph.reach_all_exits(3, &[2]), width <= 64);
            graph.nodes[1].parents.pop();
            assert!(!graph.reach_all_exits(3, &[2]));
        }
    }

    #[test]
    fn compare_all_four_vertex_dags_and_ordered_lists_to_matrix_oracle() {
        const N: usize = 4;
        const INF: usize = 100;
        let ids = ["z", "b", "a", "c"].map(|s| HashId(s.to_owned()));
        for mask in 0..64 {
            let mut dist = [[INF; N]; N];
            let mut parents = HashMap::new();
            let mut bit = 1;
            for (i, row) in dist.iter_mut().enumerate() {
                row[i] = 0;
                let mut edges = vec![];
                for j in 0..i {
                    if mask & bit != 0 {
                        row[j] = 1;
                        edges.push(ids[j].clone());
                    }
                    bit <<= 1;
                }
                parents.insert(ids[i].clone(), edges);
            }
            for k in 0..N {
                for i in 0..N {
                    for j in 0..N {
                        dist[i][j] = dist[i][j].min(dist[i][k] + dist[k][j]);
                    }
                }
            }
            for len in 1..=4 {
                for word in 0..N.pow(len) {
                    let list: Vec<_> = (0..len).map(|i| (word / N.pow(i)) % N).collect();
                    let mut fetched = HashSet::new();
                    let g = Ancestry::load(list.iter().map(|&i| &ids[i]), |id| {
                        assert!(fetched.insert(id.clone()), "repeated parent lookup");
                        Ok(parents[id].clone())
                    })
                    .unwrap();
                    let mut heads = vec![];
                    for &v in &list {
                        if !heads.contains(&v) && !list.iter().any(|&u| u != v && dist[u][v] < INF)
                        {
                            heads.push(v);
                        }
                    }
                    let oracle = |input: &[usize]| {
                        (0..N)
                            .filter(|&j| {
                                input.len() >= 2 && input.iter().all(|&i| dist[i][j] < INF)
                            })
                            .map(|j| {
                                (
                                    input.iter().map(|&i| dist[i][j]).sum::<usize>(),
                                    ids[j].clone(),
                                )
                            })
                            .min()
                            .map(|(_, id)| id)
                    };
                    assert_eq!(g.maximal().map(|(i, _)| list[i]).collect::<Vec<_>>(), heads);
                    let planned = g.planner_base();
                    assert_eq!(planned, oracle(&heads));
                    assert_eq!(g.raw_base(), oracle(&list));
                    assert_eq!(g.repair_base(planned.as_ref()), oracle(&list));
                }
            }
        }
    }

    /// What compose planning did before this reader, over an in-memory parent
    /// map: a pairwise full-walk ancestor filter, then one full breadth-first
    /// search per input. Kept only as the oracle for the differential tests.
    struct OldWalk<'a>(&'a HashMap<DeltaId, Vec<DeltaId>>);

    impl OldWalk<'_> {
        fn parents(&self, id: &DeltaId) -> &[DeltaId] {
            self.0.get(id).map_or(&[], Vec::as_slice)
        }

        fn is_ancestor(&self, ancestor: &DeltaId, descendant: &DeltaId) -> bool {
            let mut visited = HashSet::from([descendant.clone()]);
            let mut queue = VecDeque::from([descendant.clone()]);
            while let Some(cur) = queue.pop_front() {
                for p in self.parents(&cur) {
                    if p == ancestor {
                        return true;
                    }
                    if visited.insert(p.clone()) {
                        queue.push_back(p.clone());
                    }
                }
            }
            ancestor == descendant
        }

        /// Positions of the inputs the old planner kept.
        fn minimal(&self, ids: &[DeltaId]) -> Vec<usize> {
            let subsumed = |i: usize| {
                ids.iter().enumerate().any(|(j, other)| {
                    i != j
                        && if &ids[i] == other {
                            j < i
                        } else {
                            self.is_ancestor(&ids[i], other)
                        }
                })
            };
            (0..ids.len()).filter(|&i| !subsumed(i)).collect()
        }

        fn find_lca_id(&self, ids: &[DeltaId]) -> Option<DeltaId> {
            if ids.len() < 2 {
                return None;
            }
            let maps: Vec<HashMap<DeltaId, usize>> = ids
                .iter()
                .map(|id| {
                    let mut dist = HashMap::from([(id.clone(), 0)]);
                    let mut queue = VecDeque::from([(id.clone(), 0)]);
                    while let Some((cur, d)) = queue.pop_front() {
                        for p in self.parents(&cur) {
                            if !dist.contains_key(p) {
                                dist.insert(p.clone(), d + 1);
                                queue.push_back((p.clone(), d + 1));
                            }
                        }
                    }
                    dist
                })
                .collect();
            maps[0]
                .keys()
                .filter_map(|cand| {
                    let total = maps
                        .iter()
                        .map(|m| m.get(cand).copied())
                        .sum::<Option<usize>>()?;
                    Some((total, cand))
                })
                .min()
                .map(|(_, id)| id.clone())
        }
    }

    /// SplitMix64: seeded and dependency-free, so failures replay exactly.
    struct Rng(u64);

    impl Rng {
        fn next(&mut self) -> u64 {
            self.0 = self.0.wrapping_add(0x9e37_79b9_7f4a_7c15);
            let mut z = self.0;
            z = (z ^ (z >> 30)).wrapping_mul(0xbf58_476d_1ce4_e5b9);
            z = (z ^ (z >> 27)).wrapping_mul(0x94d0_49bb_1331_11eb);
            z ^ (z >> 31)
        }

        fn below(&mut self, n: usize) -> usize {
            (self.next() % n as u64) as usize
        }
    }

    const SHAPES: usize = 6;

    /// Parent lists by node number. Parents always have smaller numbers.
    fn random_dag(shape: usize, rng: &mut Rng) -> Vec<Vec<usize>> {
        let mut dag: Vec<Vec<usize>> = vec![vec![]];
        let chain = |dag: &mut Vec<Vec<usize>>, from: usize, len: usize| {
            let mut tip = from;
            for _ in 0..len {
                dag.push(vec![tip]);
                tip = dag.len() - 1;
            }
            tip
        };
        match shape {
            // Linear chain.
            0 => {
                chain(&mut dag, 0, 1 + rng.below(40));
            }
            // Repeated fork-and-join diamonds, sometimes left open at the tip.
            1 => {
                let mut tip = 0;
                for _ in 0..1 + rng.below(8) {
                    let left = chain(&mut dag, tip, 1 + rng.below(3));
                    let right = chain(&mut dag, tip, 1 + rng.below(3));
                    dag.push(vec![left, right]);
                    tip = dag.len() - 1;
                }
                chain(&mut dag, tip, rng.below(3));
                chain(&mut dag, tip, rng.below(3));
            }
            // Criss-cross: each line repeatedly merges the other's previous tip.
            2 => {
                let trunk = chain(&mut dag, 0, rng.below(4));
                let (mut a, mut b) = (chain(&mut dag, trunk, 1), chain(&mut dag, trunk, 1));
                for _ in 0..1 + rng.below(6) {
                    dag.push(vec![a, b]);
                    dag.push(vec![b, a]);
                    (a, b) = (dag.len() - 2, dag.len() - 1);
                    a = chain(&mut dag, a, rng.below(2));
                    b = chain(&mut dag, b, rng.below(2));
                }
            }
            // Unrelated roots: several components that never join.
            3 => {
                for _ in 0..1 + rng.below(3) {
                    dag.push(vec![]);
                    let root = dag.len() - 1;
                    let tip = chain(&mut dag, root, rng.below(6));
                    chain(&mut dag, tip, rng.below(4));
                    chain(&mut dag, tip, rng.below(4));
                }
                chain(&mut dag, 0, rng.below(6));
            }
            // Random merges within a recent window, with occasional new roots.
            4 => {
                let window = 1 + rng.below(8);
                for i in 1..2 + rng.below(60) {
                    let mut parents = vec![];
                    for _ in 0..rng.below(4) {
                        let p = i - 1 - rng.below(window.min(i));
                        if !parents.contains(&p) {
                            parents.push(p);
                        }
                    }
                    dag.push(parents);
                }
            }
            // A long trunk with short branches, where the reader stops early.
            _ => {
                let trunk = chain(&mut dag, 0, 20 + rng.below(280));
                for _ in 0..2 + rng.below(3) {
                    let fork = if rng.below(2) == 0 {
                        trunk - rng.below(4)
                    } else {
                        rng.below(trunk + 1)
                    };
                    chain(&mut dag, fork, rng.below(7));
                }
            }
        }
        dag
    }

    /// Pick an ordered input list: mostly childless tips, otherwise recent
    /// or arbitrary nodes, sometimes with a repeated input and sometimes with
    /// an ancestor of another input.
    fn random_inputs(dag: &[Vec<usize>], rng: &mut Rng) -> Vec<usize> {
        let n = dag.len();
        let mut has_child = vec![false; n];
        for &p in dag.iter().flatten() {
            has_child[p] = true;
        }
        let tips: Vec<usize> = (0..n).filter(|&i| !has_child[i]).collect();
        let mut list = vec![];
        for _ in 0..1 + rng.below(4) {
            list.push(match rng.below(4) {
                0 | 1 => tips[rng.below(tips.len())],
                2 => n - 1 - rng.below(n.min(6)),
                _ => rng.below(n),
            });
        }
        if rng.below(3) == 0 {
            list.push(list[rng.below(list.len())]);
        }
        if rng.below(3) == 0 {
            let mut node = list[rng.below(list.len())];
            for _ in 0..1 + rng.below(5) {
                if let Some(&p) = dag[node].get(rng.below(dag[node].len().max(1))) {
                    node = p;
                }
            }
            list.push(node);
        }
        // Fisher-Yates, so the extra inputs land anywhere in the list.
        for i in (1..list.len()).rev() {
            list.swap(i, rng.below(i + 1));
        }
        list
    }

    #[test]
    fn random_dags_match_the_old_full_walk() {
        let store_dir = tempfile::tempdir().unwrap();
        let store = VepoStore::init(store_dir.path()).unwrap();
        // Shadow the real table so the rows need no matching Delta payloads.
        store
            .conn
            .execute_batch(
                "CREATE TEMP TABLE delta_parents(delta_id TEXT, parent_id TEXT, ord INTEGER)",
            )
            .unwrap();
        // Count the cases of each kind so no category is silently empty.
        let (mut repeated, mut stacked, mut wide, mut unrelated, mut merges, mut partial) =
            (0, 0, 0, 0, 0, 0);
        for seed in 0..1200u64 {
            let mut rng = Rng(seed);
            let shape = seed as usize % SHAPES;
            let dag = random_dag(shape, &mut rng);
            // Random IDs, so ties are not broken in discovery order.
            let ids: Vec<DeltaId> = (0..dag.len())
                .map(|_| HashId(format!("{:016x}", rng.next())))
                .collect();
            let parents: HashMap<DeltaId, Vec<DeltaId>> = dag
                .iter()
                .enumerate()
                .map(|(i, ps)| (ids[i].clone(), ps.iter().map(|&p| ids[p].clone()).collect()))
                .collect();
            let old = OldWalk(&parents);
            let through_sqlite = seed % 25 < SHAPES as u64;
            if through_sqlite {
                store
                    .conn
                    .execute_batch("BEGIN; DELETE FROM delta_parents")
                    .unwrap();
                for (child, ps) in dag.iter().enumerate() {
                    for (ord, &p) in ps.iter().enumerate() {
                        store
                            .conn
                            .execute(
                                "INSERT INTO delta_parents VALUES (?1, ?2, ?3)",
                                rusqlite::params![ids[child].as_str(), ids[p].as_str(), ord as i64],
                            )
                            .unwrap();
                    }
                }
                store.conn.execute_batch("COMMIT").unwrap();
            }
            for round in 0..8 {
                let picked = random_inputs(&dag, &mut rng);
                let list: Vec<DeltaId> = picked.iter().map(|&n| ids[n].clone()).collect();
                let context = format!("seed {seed} round {round} shape {shape} inputs {picked:?}");

                let mut fetched = HashSet::new();
                let graph = Ancestry::load(list.iter(), |id| {
                    assert!(fetched.insert(id.clone()), "repeated lookup: {context}");
                    Ok(parents[id].clone())
                })
                .unwrap();

                // Mirror compose_checked_with_base: heads, planner base, repair base.
                let heads: Vec<usize> = graph.maximal().map(|(i, _)| i).collect();
                let old_heads = old.minimal(&list);
                assert_eq!(heads, old_heads, "heads: {context}");
                let head_ids: Vec<DeltaId> = heads.iter().map(|&i| list[i].clone()).collect();
                let planned = if heads.len() > 1 {
                    graph.planner_base()
                } else {
                    None
                };
                assert_eq!(planned, old.find_lca_id(&head_ids), "planner: {context}");
                let old_base = old.find_lca_id(&list);
                assert_eq!(
                    graph.repair_base(planned.as_ref()),
                    old_base,
                    "repair: {context}"
                );
                if through_sqlite {
                    assert_eq!(store.find_lca_id(&list).unwrap(), old_base, "{context}");
                }

                let distinct = picked.iter().collect::<HashSet<_>>().len();
                repeated += usize::from(distinct < list.len());
                stacked += usize::from(heads.len() < distinct);
                wide += usize::from(distinct >= 3);
                unrelated += usize::from(heads.len() > 1 && planned.is_none());
                merges += usize::from(heads.len() > 1 && planned.is_some());
                partial += usize::from(distinct > 1 && fetched.len() < dag.len() / 2);
            }
        }
        for (kind, cases) in [
            ("repeated inputs", repeated),
            ("an input that is an ancestor of another", stacked),
            ("three or more distinct inputs", wide),
            ("heads with no common ancestor", unrelated),
            ("heads with a common ancestor", merges),
            ("answers from under half of the rows", partial),
        ] {
            assert!(cases >= 1000, "only {cases} cases with {kind}");
        }
    }

    #[test]
    fn a_bad_row_matters_only_when_the_answer_depends_on_it() {
        // A deliberate difference from the old full walk, which read every
        // ancestor row and so failed on any unreadable one. Here two tips on
        // a trunk never open the trunk's older rows. The certificate holds
        // for any acyclic content of unread rows, so the answer cannot
        // depend on them. A query that does need the row still fails.
        let ids: Vec<DeltaId> = (0..12).map(|i| HashId(format!("t{i:02}"))).collect();
        let [a, b] = ["a", "b"].map(|s| HashId(s.to_owned()));
        let bad = &ids[5];
        let read = |id: &DeltaId| {
            if id == bad {
                return Err(StoreError::NotFound("unreadable parent row".into()));
            }
            Ok(match id.as_str() {
                "a" | "b" => vec![ids[11].clone()],
                "t00" => vec![],
                trunk => vec![ids[trunk[1..].parse::<usize>().unwrap() - 1].clone()],
            })
        };

        let near = Ancestry::load([&a, &b].into_iter(), read).unwrap();
        assert_eq!(near.planner_base(), Some(ids[11].clone()));
        assert_eq!(near.repair_base(Some(&ids[11])), Some(ids[11].clone()));

        assert!(Ancestry::load([&a, &ids[2]].into_iter(), read).is_err());
    }

    // ---- Exhaustive and deep differential tests against the old full walk ----

    /// What compose takes from the reader: the kept input positions, the
    /// planner base, the repair base and `find_lca_id` over the whole list.
    type Answer = (
        Vec<usize>,
        Option<DeltaId>,
        Option<DeltaId>,
        Option<DeltaId>,
    );

    /// Cases, early stops, early stops on a power-of-two row count of at
    /// least eight, and cases with exactly two distinct inputs.
    type Counts = [u64; 4];

    /// Returns the answer and the number of parent rows read.
    fn reader_answer(
        list: &[DeltaId],
        parents: &HashMap<DeltaId, Vec<DeltaId>>,
    ) -> Result<(Answer, usize), String> {
        let run = || {
            let mut fetched = HashSet::new();
            let mut repeated = false;
            let graph = Ancestry::load(list.iter(), |id| {
                repeated |= !fetched.insert(id.clone());
                Ok(parents[id].clone())
            })
            .map_err(|e| format!("load failed: {e:?}"))?;
            if repeated {
                return Err("repeated parent lookup".to_owned());
            }
            let heads: Vec<usize> = graph.maximal().map(|(i, _)| i).collect();
            let planned = if heads.len() > 1 {
                graph.planner_base()
            } else {
                None
            };
            let repair = graph.repair_base(planned.as_ref());
            let raw = if list.len() < 2 {
                None
            } else {
                graph.raw_base()
            };
            Ok(((heads, planned, repair, raw), fetched.len()))
        };
        std::panic::catch_unwind(std::panic::AssertUnwindSafe(run))
            .unwrap_or_else(|_| Err("the reader panicked".to_owned()))
    }

    fn old_answer(list: &[DeltaId], parents: &HashMap<DeltaId, Vec<DeltaId>>) -> Answer {
        let old = OldWalk(parents);
        let heads = old.minimal(list);
        let head_ids: Vec<DeltaId> = heads.iter().map(|&i| list[i].clone()).collect();
        let base = old.find_lca_id(list);
        (heads, old.find_lca_id(&head_ids), base.clone(), base)
    }

    /// The old algorithm again, over node numbers and one shortest-distance
    /// matrix per graph. Checked against [OldWalk] wherever both run.
    struct Matrix(Vec<Vec<usize>>);

    impl Matrix {
        const FAR: usize = usize::MAX;

        fn new(dag: &[Vec<usize>]) -> Self {
            let mut all = vec![];
            for source in 0..dag.len() {
                let mut dist = vec![Self::FAR; dag.len()];
                dist[source] = 0;
                let mut queue = VecDeque::from([source]);
                while let Some(n) = queue.pop_front() {
                    for &p in &dag[n] {
                        if dist[p] == Self::FAR {
                            dist[p] = dist[n] + 1;
                            queue.push_back(p);
                        }
                    }
                }
                all.push(dist);
            }
            Self(all)
        }

        fn base(&self, input: &[usize], ids: &[DeltaId]) -> Option<DeltaId> {
            if input.len() < 2 {
                return None;
            }
            (0..ids.len())
                .filter(|&j| input.iter().all(|&i| self.0[i][j] != Self::FAR))
                .map(|j| (input.iter().map(|&i| self.0[i][j]).sum::<usize>(), &ids[j]))
                .min()
                .map(|(_, id)| id.clone())
        }

        fn answer(&self, list: &[usize], ids: &[DeltaId]) -> Answer {
            let subsumed = |i: usize| {
                list.iter().enumerate().any(|(j, &other)| {
                    i != j
                        && if list[i] == other {
                            j < i
                        } else {
                            self.0[other][list[i]] != Self::FAR
                        }
                })
            };
            let heads: Vec<usize> = (0..list.len()).filter(|&i| !subsumed(i)).collect();
            let head_nodes: Vec<usize> = heads.iter().map(|&i| list[i]).collect();
            let base = self.base(list, ids);
            (heads, self.base(&head_nodes, ids), base.clone(), base)
        }

        fn closure(&self, list: &[usize]) -> usize {
            (0..self.0.len())
                .filter(|&j| list.iter().any(|&i| self.0[i][j] != Self::FAR))
                .count()
        }
    }

    fn in_parallel(jobs: u64, work: impl Fn(u64) -> Result<Counts, String> + Sync) -> Counts {
        use std::sync::atomic::{AtomicBool, AtomicU64, Ordering::Relaxed};
        let next = AtomicU64::new(0);
        let failed = AtomicBool::new(false);
        let threads = std::thread::available_parallelism().map_or(1, |n| n.get());
        let results: Vec<Result<Counts, String>> = std::thread::scope(|scope| {
            let workers: Vec<_> = (0..threads)
                .map(|_| {
                    scope.spawn(|| {
                        let mut total = Counts::default();
                        while !failed.load(Relaxed) {
                            let job = next.fetch_add(1, Relaxed);
                            if job >= jobs {
                                break;
                            }
                            match work(job) {
                                Ok(counts) => {
                                    for (t, c) in total.iter_mut().zip(counts) {
                                        *t += c;
                                    }
                                }
                                Err(e) => {
                                    failed.store(true, Relaxed);
                                    return Err(e);
                                }
                            }
                        }
                        Ok(total)
                    })
                })
                .collect();
            workers.into_iter().map(|w| w.join().unwrap()).collect()
        });
        let mut total = Counts::default();
        for result in results {
            match result {
                Ok(counts) => {
                    for (t, c) in total.iter_mut().zip(counts) {
                        *t += c;
                    }
                }
                Err(e) => panic!("{e}"),
            }
        }
        total
    }

    /// Compare one graph and one ordered input list. `old` also runs the
    /// literal copy of the old code, not only its matrix form.
    fn compare(
        dag: &[Vec<usize>],
        matrix: &Matrix,
        ids: &[DeltaId],
        parents: &HashMap<DeltaId, Vec<DeltaId>>,
        picked: &[usize],
        old: bool,
        counts: &mut Counts,
    ) -> Result<(), String> {
        let list: Vec<DeltaId> = picked.iter().map(|&n| ids[n].clone()).collect();
        let describe = |what: &str, expected: &dyn std::fmt::Debug, got: &dyn std::fmt::Debug| {
            let edges: Vec<String> = dag
                .iter()
                .enumerate()
                .map(|(i, _)| {
                    let ps: Vec<&str> = parents[&ids[i]].iter().map(|p| p.as_str()).collect();
                    format!("{}->{:?}", ids[i].as_str(), ps)
                })
                .collect();
            let names: Vec<&str> = list.iter().map(|id| id.as_str()).collect();
            format!(
                "{what}\n inputs (node numbers) {picked:?}\n inputs (ids) {names:?}\n \
                 rows child->parents {edges:?}\n parents by node number {dag:?}\n \
                 expected (heads, planner, repair, find_lca_id) {expected:?}\n got {got:?}"
            )
        };
        let expected = matrix.answer(picked, ids);
        if old {
            let literal = old_answer(&list, parents);
            if literal != expected {
                return Err(describe("ORACLES DISAGREE", &literal, &expected));
            }
        }
        let (got, reads) = reader_answer(&list, parents)
            .map_err(|e| describe(&format!("READER ERROR: {e}"), &expected, &"none"))?;
        if got != expected {
            return Err(describe(
                "READER DIFFERS FROM THE OLD WALK",
                &expected,
                &got,
            ));
        }
        let distinct = picked.iter().collect::<HashSet<_>>().len();
        let early = distinct > 1 && reads < matrix.closure(picked);
        counts[0] += 1;
        counts[1] += u64::from(early);
        counts[2] += u64::from(early && reads >= 8 && reads.is_power_of_two());
        counts[3] += u64::from(distinct == 2);
        Ok(())
    }

    fn parent_rows(dag: &[Vec<usize>], ids: &[DeltaId]) -> HashMap<DeltaId, Vec<DeltaId>> {
        dag.iter()
            .enumerate()
            .map(|(i, ps)| (ids[i].clone(), ps.iter().map(|&p| ids[p].clone()).collect()))
            .collect()
    }

    fn permutations(n: usize) -> Vec<Vec<usize>> {
        if n == 0 {
            return vec![vec![]];
        }
        let mut all = vec![];
        for shorter in permutations(n - 1) {
            for at in 0..n {
                let mut longer = shorter.clone();
                longer.insert(at, n - 1);
                all.push(longer);
            }
        }
        all
    }

    /// ID order ascending with the node number, descending, then shuffles.
    fn sampled_labelings(n: usize, shuffles: usize) -> Vec<Vec<usize>> {
        let mut rng = Rng(n as u64);
        let mut all = vec![(0..n).collect::<Vec<_>>(), (0..n).rev().collect()];
        for _ in 0..shuffles {
            let mut order: Vec<usize> = (0..n).collect();
            for i in (1..n).rev() {
                order.swap(i, rng.below(i + 1));
            }
            all.push(order);
        }
        all
    }

    /// Every DAG on `n` nodes up to relabelling (edges only from a higher to
    /// a lower node number), under each ID order in `labelings`, with each
    /// node's parent rows in ascending and in descending order, against
    /// every ordered input list (repeats included) of each length in `lens`.
    fn exhaust(n: usize, labelings: &[Vec<usize>], lens: &[u32], old: bool) -> Counts {
        let pairs = n * n.saturating_sub(1) / 2;
        let labelings: Vec<Vec<DeltaId>> = labelings
            .iter()
            .map(|order| {
                order
                    .iter()
                    .map(|&rank| HashId(((b'a' + rank as u8) as char).to_string()))
                    .collect()
            })
            .collect();
        let lists: Vec<Vec<usize>> = lens
            .iter()
            .flat_map(|&len| {
                (0..n.pow(len)).map(move |word| (0..len).map(|i| (word / n.pow(i)) % n).collect())
            })
            .collect();
        let counts = in_parallel(1 << pairs, |mask| {
            let mut counts = Counts::default();
            let mut dag = vec![vec![]; n];
            let mut bit = 0;
            for (i, ps) in dag.iter_mut().enumerate() {
                for j in 0..i {
                    if mask >> bit & 1 == 1 {
                        ps.push(j);
                    }
                    bit += 1;
                }
            }
            let matrix = Matrix::new(&dag);
            for descending in [false, true] {
                if descending {
                    if dag.iter().all(|ps| ps.len() < 2) {
                        continue;
                    }
                    dag.iter_mut().for_each(|ps| ps.reverse());
                }
                for ids in &labelings {
                    let parents = parent_rows(&dag, ids);
                    for picked in &lists {
                        compare(&dag, &matrix, ids, &parents, picked, old, &mut counts)
                            .map_err(|e| format!("n={n} mask={mask:#x}: {e}"))?;
                    }
                }
            }
            Ok(counts)
        });
        eprintln!(
            "exhaust n={n} labelings={} lens={lens:?} literal_oracle={old}: {} cases, \
             {} stopped early, {} with two distinct inputs",
            labelings.len(),
            counts[0],
            counts[1],
            counts[3]
        );
        counts
    }

    #[test]
    fn every_small_dag_matches_the_old_full_walk() {
        // Fast enough for a debug build. Up to four nodes under every ID
        // order, then five nodes under six.
        let mut early = 0;
        for n in 1..=4 {
            early += exhaust(n, &permutations(n), &[2, 3, 4], true)[1];
        }
        early += exhaust(5, &sampled_labelings(5, 4), &[2, 3], true)[1];
        assert!(early > 100_000, "only {early} early stops");
    }

    #[test]
    #[ignore = "release only: about 200 million cases"]
    fn every_five_node_dag_under_every_id_order_matches_the_old_full_walk() {
        exhaust(5, &permutations(5), &[2, 3, 4], true);
    }

    #[test]
    #[ignore = "release only: about 330 million cases"]
    fn every_six_node_dag_matches_the_old_full_walk() {
        // The matrix form of the old walk alone. It agrees with the literal
        // copy on every smaller case above and on the deep search below.
        exhaust(6, &sampled_labelings(6, 8), &[2, 3], false);
        exhaust(6, &sampled_labelings(6, 0), &[4], false);
    }

    #[test]
    #[ignore = "release only: billions of cases"]
    fn every_seven_node_dag_matches_the_old_full_walk() {
        exhaust(7, &sampled_labelings(7, 1), &[2, 3], false);
    }

    const DEEP_SHAPES: usize = 7;

    /// Deep graphs with shortcut edges, and the nodes a compose would
    /// typically name. Parents always have smaller numbers.
    fn deep_dag(shape: usize, rng: &mut Rng) -> (Vec<Vec<usize>>, Vec<usize>) {
        let mut dag: Vec<Vec<usize>> = vec![vec![]];
        let pct = |rng: &mut Rng, p: usize| rng.below(100) < p;
        let add = |ps: &mut Vec<usize>, p: usize| {
            if !ps.contains(&p) {
                ps.push(p);
            }
        };
        let mut tips = vec![];
        match shape {
            // Two rails with rungs, short skips and far shortcuts.
            0 => {
                for _ in 0..rng.below(40) {
                    dag.push(vec![dag.len() - 1]);
                }
                let base = dag.len() - 1;
                let depth = 10 + rng.below(191);
                let lag = if rng.below(2) == 0 {
                    0
                } else {
                    rng.below(depth)
                };
                let rung = [0, 5, 20, 60][rng.below(4)];
                let skip = [0, 3, 15][rng.below(3)];
                let far = [0, 1, 5][rng.below(3)];
                let mut rails = [vec![base], vec![base]];
                if rng.below(8) == 0 {
                    dag.push(vec![]);
                    rails[1] = vec![dag.len() - 1];
                }
                for level in 0..depth {
                    let before = [rails[0].len() - 1, rails[1].len() - 1];
                    for side in 0..2 {
                        if side == 1 && level < lag {
                            continue;
                        }
                        let mut ps = vec![rails[side][before[side]]];
                        if pct(rng, rung) {
                            add(&mut ps, rails[1 - side][before[1 - side]]);
                        }
                        if pct(rng, skip) {
                            let rail = &rails[rng.below(2)];
                            let back = 1 + rng.below(9);
                            add(
                                &mut ps,
                                rail[rail.len().saturating_sub(back).min(rail.len() - 1)],
                            );
                        }
                        if pct(rng, far) {
                            add(&mut ps, rng.below(dag.len()));
                        }
                        dag.push(ps);
                        rails[side].push(dag.len() - 1);
                    }
                }
                tips = vec![*rails[0].last().unwrap(), *rails[1].last().unwrap()];
            }
            // Layers. Full bipartite steps make several shared exits.
            1 => {
                let width = 1 + rng.below(4);
                let full = [0, 50, 90, 100][rng.below(4)];
                let shortcut = [0, 2, 10][rng.below(3)];
                let roots = [0, 0, 2][rng.below(3)];
                let mut prev = vec![0];
                for _ in 0..5 + rng.below(80) {
                    let mut layer = vec![];
                    for _ in 0..1 + rng.below(width) {
                        let mut ps = vec![];
                        if !pct(rng, roots) {
                            if pct(rng, full) {
                                ps = prev.clone();
                            } else {
                                ps.push(prev[rng.below(prev.len())]);
                                for &p in &prev {
                                    if rng.below(3) == 0 {
                                        add(&mut ps, p);
                                    }
                                }
                            }
                            if pct(rng, shortcut) {
                                add(&mut ps, rng.below(dag.len()));
                            }
                        }
                        dag.push(ps);
                        layer.push(dag.len() - 1);
                    }
                    prev = layer;
                }
                tips = prev;
            }
            // Two branches of unequal length off a trunk, with shortcuts.
            2 => {
                let trunk = 10 + rng.below(200);
                for _ in 0..trunk {
                    dag.push(vec![dag.len() - 1]);
                }
                for _ in 0..2 {
                    let mut tip = trunk - rng.below(trunk.min(30) + 1);
                    for _ in 0..rng.below(40) {
                        dag.push(vec![tip]);
                        tip = dag.len() - 1;
                    }
                    tips.push(tip);
                }
                for _ in 0..rng.below(7) {
                    let from = if rng.below(2) == 0 {
                        tips[rng.below(2)]
                    } else {
                        dag.len() - 1 - rng.below((dag.len() - 1).min(80))
                    };
                    if from > 0 {
                        let to = if rng.below(2) == 0 {
                            rng.below(from)
                        } else {
                            from - 1 - rng.below(from.min(12))
                        };
                        add(&mut dag[from], to);
                    }
                }
            }
            // Merges within a recent window, with far shortcuts.
            3 => {
                let window = 2 + rng.below(12);
                let far = [0, 1, 5][rng.below(3)];
                for i in 1..10 + rng.below(300) {
                    let mut ps = vec![];
                    for _ in 0..1 + rng.below(3) {
                        add(&mut ps, i - 1 - rng.below(window.min(i)));
                    }
                    if pct(rng, far) {
                        add(&mut ps, rng.below(i));
                    }
                    dag.push(ps);
                }
            }
            // Small dense graphs just beyond the exhaustive sizes.
            4 => {
                let density = [15, 30, 50][rng.below(3)];
                for i in 1..7 + rng.below(12) {
                    let ps = (0..i).filter(|_| pct(rng, density)).collect();
                    dag.push(ps);
                }
            }
            // A near merge whose history later meets a node that one input
            // also names directly. Repeat counts then decide the winner.
            5 => {
                let side_root = rng.below(2) == 0;
                if side_root {
                    dag.push(vec![]);
                }
                let mut tip = 0;
                for _ in 0..2 + rng.below(12) {
                    let mut ps = vec![tip];
                    if side_root && rng.below(6) == 0 {
                        ps.push(1);
                    }
                    dag.push(ps);
                    tip = dag.len() - 1;
                }
                let trunk = dag.len();
                let spare: Vec<usize> = (0..rng.below(3))
                    .map(|_| {
                        dag.push(vec![]);
                        dag.len() - 1
                    })
                    .collect();
                let mut lens = [rng.below(3), rng.below(3)];
                if lens == [0, 0] {
                    lens[rng.below(2)] = 1;
                }
                for len in lens {
                    let mut line = tip;
                    for _ in 0..len {
                        dag.push(vec![line]);
                        line = dag.len() - 1;
                    }
                    tips.push(line);
                }
                for _ in 0..1 + rng.below(3) {
                    let from = if rng.below(4) == 0 {
                        trunk + spare.len() + rng.below(dag.len() - trunk - spare.len())
                    } else {
                        tips[rng.below(2)]
                    };
                    if from >= trunk {
                        add(&mut dag[from], rng.below(trunk));
                    }
                }
                for &root in &spare {
                    let from = tips[rng.below(2)];
                    if from >= trunk {
                        add(&mut dag[from], root);
                    }
                }
            }
            // Octopus merges over many short lines that join far below.
            _ => {
                let trunk = 1 + rng.below(30);
                for _ in 0..trunk {
                    dag.push(vec![dag.len() - 1]);
                }
                let mut lines = vec![];
                for _ in 0..2 + rng.below(9) {
                    let mut tip = rng.below(trunk + 1);
                    for _ in 0..1 + rng.below(12) {
                        dag.push(vec![tip]);
                        tip = dag.len() - 1;
                    }
                    lines.push(tip);
                }
                for _ in 0..2 {
                    let mut ps = vec![];
                    for _ in 0..2 + rng.below(6) {
                        add(&mut ps, lines[rng.below(lines.len())]);
                    }
                    if rng.below(4) == 0 {
                        add(&mut ps, rng.below(dag.len()));
                    }
                    dag.push(ps);
                    let mut tip = dag.len() - 1;
                    for _ in 0..rng.below(4) {
                        dag.push(vec![tip]);
                        tip = dag.len() - 1;
                    }
                    tips.push(tip);
                }
            }
        }
        // Rows come back in no promised order.
        for ps in &mut dag {
            for i in (1..ps.len()).rev() {
                ps.swap(i, rng.below(i + 1));
            }
        }
        if tips.is_empty() {
            let mut has_child = vec![false; dag.len()];
            for &p in dag.iter().flatten() {
                has_child[p] = true;
            }
            tips = (0..dag.len()).filter(|&i| !has_child[i]).collect();
        }
        (dag, tips)
    }

    /// Mostly two distinct inputs, since only pairs use the distance
    /// certificate, with unequal repeat counts and sometimes more inputs.
    fn deep_inputs(n: usize, tips: &[usize], rng: &mut Rng) -> Vec<usize> {
        let mut list = vec![];
        let wanted = if rng.below(10) < 7 {
            2
        } else {
            3 + rng.below(3)
        };
        for _ in 0..wanted {
            list.push(match rng.below(10) {
                0..=5 => tips[rng.below(tips.len())],
                6..=8 => n - 1 - rng.below(n.min(8)),
                _ => rng.below(n),
            });
        }
        if list.len() == 2 && list[0] == list[1] {
            list[1] = n - 1 - rng.below(n.min(8));
        }
        if rng.below(3) == 0 {
            let again = list[rng.below(list.len())];
            let copies = if rng.below(2) == 0 {
                1 + rng.below(8)
            } else {
                [1, 1, 2, 3, 7, 300][rng.below(6)]
            };
            list.extend(std::iter::repeat_n(again, copies));
        }
        for i in (1..list.len()).rev() {
            list.swap(i, rng.below(i + 1));
        }
        list
    }

    fn deep_search(seeds: std::ops::Range<u64>) -> Counts {
        let first = seeds.start;
        let counts = in_parallel(seeds.end - seeds.start, |job| {
            let seed = first + job;
            let mut rng = Rng(seed ^ 0xdee9_5ea2_c400_0000);
            let shape = seed as usize % DEEP_SHAPES;
            let (dag, tips) = deep_dag(shape, &mut rng);
            let ids: Vec<DeltaId> = (0..dag.len())
                .map(|_| HashId(format!("{:016x}", rng.next())))
                .collect();
            let parents = parent_rows(&dag, &ids);
            let matrix = Matrix::new(&dag);
            let mut counts = Counts::default();
            for round in 0..8 {
                let picked = deep_inputs(dag.len(), &tips, &mut rng);
                compare(&dag, &matrix, &ids, &parents, &picked, true, &mut counts)
                    .map_err(|e| format!("seed {seed} round {round} shape {shape}: {e}"))?;
            }
            Ok(counts)
        });
        eprintln!(
            "deep search seeds {seeds:?}: {} cases, {} stopped early, {} of those on a \
             power-of-two row count >= 8, {} with two distinct inputs",
            counts[0], counts[1], counts[2], counts[3]
        );
        counts
    }

    #[test]
    fn deep_shortcut_dags_match_the_old_full_walk() {
        let counts = deep_search(0..1_500);
        assert!(counts[1] >= 2_000, "only {} early stops", counts[1]);
        assert!(counts[2] >= 200, "only {} checkpoint stops", counts[2]);
    }

    #[test]
    #[ignore = "release only: 480,000 cases"]
    fn many_deep_shortcut_dags_match_the_old_full_walk() {
        let counts = deep_search(1_500..61_500);
        assert!(counts[1] >= 80_000, "only {} early stops", counts[1]);
        assert!(counts[2] >= 8_000, "only {} checkpoint stops", counts[2]);
    }

    /// Graphs on the edge of one early stop each. Weakening the named
    /// condition changes the answer here, and random search rarely builds
    /// these shapes.
    #[test]
    fn certificate_boundaries_match_the_old_full_walk() {
        type Rows = &'static [(&'static str, &'static [&'static str])];
        type Case = (
            &'static str,
            Rows,
            &'static [&'static str],
            Option<&'static str>,
            &'static str,
        );
        let cases: [Case; 4] = [
            (
                // After four rows v and w are pending and tie at three. The
                // root u is one unread edge from tying them, and it does.
                "an unread edge is charged exactly one step",
                &[
                    ("a", &["u", "c"]),
                    ("b", &["v", "w"]),
                    ("c", &["v", "w"]),
                    ("v", &["u"]),
                ],
                &["a", "b"],
                Some("u"),
                "u",
            ),
            (
                // d and c are inputs and also parents inside the first layer.
                // Counting them as exits would stop before the root.
                "only parents outside the layer are exits",
                &[
                    ("b", &["a"]),
                    ("c", &["a", "b"]),
                    ("d", &["b", "c"]),
                    ("e", &["b", "d"]),
                    ("f", &["a", "c"]),
                ],
                &["f", "e", "d", "c"],
                Some("a"),
                "c",
            ),
            (
                // x and y are the only exits, but a and b each reach one of
                // them late. z below both is nearer in total than either.
                "exits at unequal distances are not shared",
                &[
                    ("a", &["a1"]),
                    ("a1", &["a2"]),
                    ("a2", &["ua"]),
                    ("ua", &["va", "x"]),
                    ("b", &["b1"]),
                    ("b1", &["b2"]),
                    ("b2", &["ub"]),
                    ("ub", &["vb", "y"]),
                    ("c", &["l1", "r1", "p1", "q1"]),
                    ("l1", &["l2"]),
                    ("l2", &["fl"]),
                    ("fl", &["x", "y"]),
                    ("r1", &["r2"]),
                    ("r2", &["fr"]),
                    ("fr", &["x", "y"]),
                    ("p1", &["p2"]),
                    ("p2", &["va"]),
                    ("va", &["l1"]),
                    ("q1", &["q2"]),
                    ("q2", &["vb"]),
                    ("vb", &["r1"]),
                    ("x", &["z"]),
                    ("y", &["z"]),
                ],
                &["a", "b", "c"],
                Some("z"),
                "z",
            ),
            (
                // Nine copies of one input keep the nearby merge for repair,
                // while the planner counts each head once and prefers the
                // root that the other input names directly.
                "the planner score is certified apart from the repeat-weighted one",
                &[
                    ("c324", &["02aa"]),
                    ("852f", &["c324", "5ea5"]),
                    ("8a0b", &["852f"]),
                    ("7364", &["8a0b"]),
                    ("2d67", &["852f", "7364"]),
                    ("081b", &["8a0b"]),
                    ("531c", &["081b", "4217", "02aa"]),
                ],
                &[
                    "531c", "2d67", "2d67", "2d67", "2d67", "2d67", "2d67", "2d67", "2d67", "2d67",
                ],
                Some("02aa"),
                "852f",
            ),
        ];
        for (why, rows, inputs, planner, repair) in cases {
            let id = |s: &str| HashId(s.to_owned());
            let mut parents: HashMap<DeltaId, Vec<DeltaId>> = HashMap::new();
            for (child, ps) in rows {
                for p in *ps {
                    parents.entry(id(p)).or_default();
                }
                parents.insert(id(child), ps.iter().map(|p| id(p)).collect());
            }
            let list: Vec<DeltaId> = inputs.iter().map(|s| id(s)).collect();
            let expected = old_answer(&list, &parents);
            assert_eq!(expected.1, planner.map(id), "old planner base: {why}");
            assert_eq!(expected.2, Some(id(repair)), "old repair base: {why}");
            let (got, _) = reader_answer(&list, &parents).unwrap();
            assert_eq!(got, expected, "{why}");
        }
    }
}
