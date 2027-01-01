        let aliases: Vec<_> = input
            .iter()
            .enumerate()
            .map(|(i, parent)| {
                let alias = HashId(format!("zz-fresh-{i:02}"));
                store
                    .conn
                    .execute(
                        "INSERT INTO delta_parents (delta_id, parent_id, ord) VALUES (?1, ?2, 0)",
                        rusqlite::params![alias.as_str(), parent.as_str()],
                    )
                    .unwrap();
                alias
            })
            .collect();
        assert_eq!(store.find_lca_id(&aliases).unwrap().as_ref(), Some(target));
        let continued = store.ancestry(aliases.iter()).unwrap();
        assert_eq!(continued.maximal().count(), input.len());
        assert_eq!(continued.planner_base().as_ref(), Some(target));
        eprintln!(
            "arity replay vectors={tested} witnesses={witnesses:?} planner={planner_base:?} alias_planner={:?}",
            continued.planner_base()
        );
