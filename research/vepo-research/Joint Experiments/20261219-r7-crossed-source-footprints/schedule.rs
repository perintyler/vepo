fn compare_crossed_native_schedules(
    root: &Path,
    target: &str,
    stage: &str,
    paths: &[&str; 4],
    singletons: &[Option<serde_json::Value>; 4],
) {
    let expected: std::collections::BTreeMap<_, _> = singletons
        .iter()
        .enumerate()
        .filter_map(|(ordinal, file)| file.clone().map(|file| (ordinal, file)))
        .collect();
    for adaptive in [true, false] {
        let mut requested = Vec::new();
        let mut emitted = Vec::new();
        let mut observed = std::collections::BTreeMap::new();
        let mut session = Session::default();
        let mut query = |ordinals: &[usize]| {
            requested.push(ordinals.len());
            let request = Request {
                deltas: vec![target.into()],
                drafts: vec![],
                paths: ordinals.iter().map(|&i| paths[i].into()).collect(),
            };
            let (report, _) = session.run(root, request).unwrap();
            assert_eq!(report.results.len(), 1);
            match &report.results[0] {
                Outcome::Unavailable {
                    delta_id, draft, ..
                } => {
                    assert_eq!(delta_id.as_deref(), Some(target));
                    assert!(draft.is_none());
                    false
                }
                Outcome::Clean(checked) => {
                    assert_eq!(checked.delta_id, target);
                    assert!(checked.draft.is_none());
                    assert_eq!(checked.files.len(), ordinals.len());
                    for (&ordinal, file) in ordinals.iter().zip(&checked.files) {
                        assert_eq!(file.path, paths[ordinal]);
                        let value = serde_json::to_value(file).unwrap();
                        if let Some(previous) = observed.insert(ordinal, value.clone()) {
                            assert_eq!(previous, value);
                        }
                        emitted.push(ordinal);
                    }
                    true
                }
                Outcome::ParseError(checked) => panic!("unexpected syntax issue: {checked:?}"),
            }
        };
        let world = if adaptive {
            if !query(&[0, 3]) {
                assert!(query(&[2, 3]));
                "shared-git"
            } else if query(&[1, 2]) {
                "baseline"
            } else {
                "owned-cas"
            }
        } else {
            match [query(&[0, 3]), query(&[2, 3]), query(&[1])] {
                [true, true, true] => "baseline",
                [false, true, false] => "shared-git",
                [true, false, false] => "owned-cas",
                outcomes => panic!("unexpected outcome mask: {outcomes:?}"),
            }
        };
        assert_eq!(world, stage);
        assert_eq!(observed, expected);
        assert_eq!(requested, if adaptive { vec![2, 2] } else { vec![2, 2, 1] });
        let expected_emission: &[usize] = match (stage, adaptive) {
            ("baseline", true) => &[0, 3, 1, 2],
            ("baseline", false) => &[0, 3, 2, 3, 1],
            ("shared-git", _) => &[2, 3],
            ("owned-cas", _) => &[0, 3],
            _ => panic!("unexpected stage: {stage}"),
        };
        assert_eq!(emitted, expected_emission);
        eprintln!("provider-schedule stage={stage} adaptive={adaptive} requests={} paths={} emitted_ordinals={emitted:?}",
                  requested.len(), requested.iter().sum::<usize>());
    }
}
