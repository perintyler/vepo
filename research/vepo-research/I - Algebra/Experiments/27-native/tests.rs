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
        }).unwrap();
        assert_eq!(reads, 4);
        assert_eq!(graph.planner_base(), Some(x.clone()));
        assert_eq!(graph.raw_base(), Some(x));
    }

    #[test]
    fn a_distant_exit_can_still_change_the_weighted_winner() {
        let [a,b,c,u,r,v,z,w,p,q] = ["a","b","c","u","r","v","z","w","p","q"]
            .map(|s| HashId(s.into()));
        let run = |copies: usize| {
            let mut reads = 0;
            let list = std::iter::repeat_n(&a, copies).chain([&b]);
            let graph = Ancestry::load(list, |id| {
                reads += 1;
                Ok(match id.as_str() {
                    "a" => vec![c.clone(),u.clone(),r.clone()],
                    "b" | "c" => vec![v.clone()],
                    "v" => vec![z.clone()],
                    "z" => vec![w.clone()],
                    "w" => vec![p.clone(),q.clone()],
                    "p" => vec![u.clone()],
                    _ => vec![],
                })
            }).unwrap();
            (graph, reads)
        };
        let (equal, early) = run(1);
        assert_eq!(early, 8);
        assert_eq!(equal.planner_base(), Some(v.clone()));
        let (weighted, late) = run(7);
        assert!(late > early);
        assert_eq!(weighted.planner_base(), Some(v));
        assert_eq!(weighted.raw_base(), Some(u));
    }

