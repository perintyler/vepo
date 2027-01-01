//! Query-local ancestry for composition. The planner filters the inputs, but
//! repair scores the original list, and publication still records every parent.
use super::{DeltaId, HashId, StoreError, VepoStore};
use std::collections::{HashMap, VecDeque};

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
            }
        }
        Ok(graph)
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
}
