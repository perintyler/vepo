
#[test]
fn native_ancestry_winner_needs_eleven_pure_occurrences() {
    const DISTANCES: [[usize; 4]; 3] = [[3, 4, 3, 3], [3, 1, 4, 3], [3, 3, 1, 4]];
    const INF: usize = 100_000;
    let dir = tempfile::tempdir().unwrap();
    let store = VepoStore::init(dir.path()).unwrap();
    store
        .conn
        .execute_batch(
            "CREATE TEMP TABLE delta_parents(delta_id TEXT, parent_id TEXT, ord INTEGER)",
        )
        .unwrap();
    let mut ids: Vec<_> = ["tip1", "tip2", "tip3", "z-U", "a-V1", "b-V2", "c-V3"]
        .map(|name| HashId(name.to_owned()))
        .into();
    let mut edges = Vec::new();
    for (tip, row) in DISTANCES.iter().enumerate() {
        for (sink, &length) in row.iter().enumerate() {
            let mut child = tip;
            for step in 1..length {
                let parent = ids.len();
                ids.push(HashId(format!("route-{tip}-{sink}-{step}")));
                edges.push((child, parent));
                child = parent;
            }
            edges.push((child, 3 + sink));
        }
    }
    for &(child, parent) in &edges {
        store
            .conn
            .execute(
                "INSERT INTO delta_parents (delta_id, parent_id, ord) VALUES (?1, ?2, 0)",
                rusqlite::params![ids[child].as_str(), ids[parent].as_str()],
            )
            .unwrap();
    }

    let mut distances = vec![vec![INF; ids.len()]; ids.len()];
    for (i, row) in distances.iter_mut().enumerate() {
        row[i] = 0;
    }
    for &(child, parent) in &edges {
        distances[child][parent] = 1;
    }
    for through in 0..ids.len() {
        for from in 0..ids.len() {
            for to in 0..ids.len() {
                distances[from][to] =
                    distances[from][to].min(distances[from][through] + distances[through][to]);
            }
        }
    }
    for (tip, row) in DISTANCES.iter().enumerate() {
        assert_eq!(&distances[tip][3..7], row);
    }

    let pure_input = |counts: [usize; 3]| {
        counts
            .into_iter()
            .enumerate()
            .flat_map(|(tip, count)| std::iter::repeat_n(ids[tip].clone(), count))
            .collect::<Vec<_>>()
    };
    let target = &ids[3];
    let mut tested = 0;
    let mut witnesses = Vec::new();
    for arity in 2..=11 {
        for first in 0..=arity {
            for second in 0..=arity - first {
                let counts = [first, second, arity - first - second];
                let expected = ids
                    .iter()
                    .enumerate()
                    .filter(|(vertex, _)| {
                        (0..3).all(|tip| counts[tip] == 0 || distances[tip][*vertex] < INF)
                    })
                    .map(|(vertex, id)| {
                        (
                            (0..3)
                                .map(|tip| counts[tip] * distances[tip][vertex])
                                .sum::<usize>(),
                            id,
                        )
                    })
                    .min()
                    .map(|(_, id)| id);
                let input = pure_input(counts);
                let actual = store.find_lca_id(&input).unwrap();
                assert_eq!(actual.as_ref(), expected, "{counts:?}");
                tested += 1;
                if actual.as_ref() == Some(target) {
                    witnesses.push(counts);
                }
            }
        }
    }
    assert_eq!(tested, 360);
    assert_eq!(witnesses, [[7, 3, 1]]);
    for removed in 0..3 {
        let mut counts = witnesses[0];
        counts[removed] -= 1;
        assert_eq!(
            store.find_lca_id(&pure_input(counts)).unwrap().as_ref(),
            Some(&ids[4 + removed]),
        );
    }
    let input = pure_input(witnesses[0]);
    let reverse = input.iter().rev().cloned().collect::<Vec<_>>();
    assert_eq!(store.find_lca_id(&reverse).unwrap().as_ref(), Some(target));
    let planner_base = store.ancestry(input.iter()).unwrap().planner_base();
    assert_eq!(planner_base.as_ref(), Some(&ids[4]));
    assert_eq!(
        store.find_lca_id(&pure_input([1, 1, 1])).unwrap(),
        planner_base
    );
    eprintln!("arity replay vectors={tested} witnesses={witnesses:?} planner={planner_base:?}");
}
