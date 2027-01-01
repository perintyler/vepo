    #[test]
    fn repeated_input_cannot_use_a_shortcut_back_into_its_own_path() {
        let [a,b,u,v,w,c,d,e,p,q] = ["a","b","u","v","w","c","d","e","p","q"].map(|s| HashId(s.into()));
        let mut reads=0;
        let graph=Ancestry::load(std::iter::repeat_n(&a,257).chain([&b]),|id|{
            reads+=1;
            Ok(match id.as_str(){
                "a"=>vec![u.clone()],
                "b"=>vec![v.clone()],
                "u"=>vec![w.clone(),c.clone()],
                "v"=>vec![w.clone()],
                "w"=>vec![d.clone(),e.clone()],
                "c"=>vec![d.clone()],
                "d"=>vec![p.clone()],
                "e"=>vec![q.clone()],
                _=>panic!("a shortcut to u would create a cycle"),
            })
        }).unwrap();
        assert_eq!(reads,8);
        assert_eq!(graph.planner_base(),Some(w.clone()));
        assert_eq!(graph.raw_base(),Some(w));
    }

    #[test]
    fn exit_masks_only_claim_revealed_paths() {
        // The edge to an earlier-discovered node needs another pass.
        for width in [2,64,65] {
            let mut graph=Ancestry::default();
            graph.nodes.resize_with(3+width,Node::default);
            graph.nodes[2].parents=vec![1];
            graph.nodes[1].parents=(3..3+width).collect();
            assert_eq!(graph.reach_all_exits(3,&[2]),width<=64);
            graph.nodes[1].parents.pop();
            assert!(!graph.reach_all_exits(3,&[2]));
        }
    }

