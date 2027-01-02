//! Compare the status shortcut to production composition, including warning order.
use vepo_core::{
    algebra::RadarInput, compose_deltas_with_lca, BaseRef, Conflict, Delta, DeltaOp, HashId,
    OpKind, OpTier, Provenance,
};

fn head(
    author: &str,
    parent: Option<&Delta>,
    ops: Vec<DeltaOp>,
    conflicts: Vec<Conflict>,
) -> Delta {
    Delta::new(
        parent.into_iter().map(|p| p.id.clone()).collect(),
        BaseRef {
            git_oid: "abc".into(),
            repo_root: "fixture".into(),
        },
        ops,
        conflicts,
        Provenance::new(author, "radar"),
    )
}

fn replace(path: &str, base: &str, text: &str) -> DeltaOp {
    DeltaOp {
        path: path.into(),
        tier: OpTier::Structural,
        key: "decl:total#body".into(),
        op: OpKind::ReplaceDecl {
            symbol: "total".into(),
            base_hash: HashId::from_bytes(base.as_bytes()).0,
            base_text: Some(base.into()),
            text: text.into(),
        },
    }
}

fn expected_keys(a: &Delta, b: &Delta, parent: Option<&Delta>) -> Vec<String> {
    compose_deltas_with_lca(&[a, b], parent)
        .conflicts
        .into_iter()
        .filter(|c| {
            !a.conflicts
                .iter()
                .chain(&b.conflicts)
                .any(|old| old.id == c.id)
        })
        .map(|c| format!("{}::{}", c.path, c.key))
        .collect()
}

fn check(a: &Delta, b: &Delta, parent: Option<&Delta>) {
    let expected = expected_keys(a, b, parent);
    let prior = parent.map(RadarInput::new);
    let actual = RadarInput::new(a).new_conflict_keys(&RadarInput::new(b), prior.as_ref());
    assert_eq!(actual, expected, "left={:?}, right={:?}", a.ops, b.ops);
}

#[test]
fn radar_declaration_hunks_match_full_composition() {
    let root = head("root", None, vec![], vec![]);
    for newline in ["\n", "\r\n", "\r"] {
        let base = "a\nb\nc\nd\ne\nf\n".replace('\n', newline);
        // Cross every edit with itself and all peers in both orders. Include
        // shared hunks, neighboring edits, insertion boundaries and deletions.
        let edits = [
            "a\nb\nc\nd\ne\nf\n",
            "A\nb\nc\nd\ne\nf\n",
            "X\nb\nc\nd\ne\nf\n",
            "a\nB\nc\nd\ne\nf\n",
            "a\nb\nC\nd\ne\nf\n",
            "A\nb\nc\nd\ne\nF\n",
            "A\nb\nc\nD\ne\nf\n",
            "a\nb\nx\nc\nd\ne\nf\n",
            "a\nb\ny\nc\nd\ne\nf\n",
            "a\nb\nd\ne\nf\n",
            "a\nb\nc\nd\ne\nf",
            "",
        ]
        .map(|s| replace("src/math.ts", &base, &s.replace('\n', newline)));
        for left in &edits {
            let a = head("left", Some(&root), vec![left.clone()], vec![]);
            for right in &edits {
                let b = head("right", Some(&root), vec![right.clone()], vec![]);
                check(&a, &b, Some(&root));
            }
        }
    }
}

#[test]
fn radar_reused_head_matches_composition_as_peers_change() {
    let root = head("root", None, vec![], vec![]);
    let base = "a\nb\nc\nd\ne\n";
    let edit = |text| replace("math.ts", base, text);
    let left = head("left", Some(&root), vec![edit("A\nb\nc\nd\ne\n")], vec![]);
    let mut fallback = edit("a\nb\nc\nd\nE\n");
    let OpKind::ReplaceDecl { base_text, .. } = &mut fallback.op else {
        unreachable!()
    };
    *base_text = None;
    let peers = [
        edit("X\nb\nc\nd\ne\n"), // same line
        edit("a\nb\nc\nd\nE\n"), // disjoint
        fallback,                // same replacement as the clean peer, missing merge base
        edit("A\nb\nc\nd\ne\n"), // identical
        edit("a\nB\nc\nd\ne\n"), // adjacent
        edit("A\nb\nc\nd\nE\n"), // shared hunk
    ]
    .map(|op| head("peer", Some(&root), vec![op], vec![]));
    let prior = RadarInput::new(&root);
    let input = RadarInput::new(&left);
    let inputs = peers.each_ref().map(RadarInput::new);
    for i in [0, 1, 2, 1, 3, 4, 5, 0, 5, 2, 1, 4, 3, 0] {
        assert_eq!(
            input.new_conflict_keys(&inputs[i], Some(&prior)),
            expected_keys(&left, &peers[i], Some(&root)),
            "peer {i}",
        );
        assert_eq!(
            inputs[i].new_conflict_keys(&input, Some(&prior)),
            expected_keys(&peers[i], &left, Some(&root)),
            "peer {i} reversed",
        );
    }
}

#[test]
fn radar_declaration_fallbacks_match_full_composition() {
    let base = "a\nb\nc";
    let left = replace("math.ts", base, "A\nb\nc");
    let right = replace("math.ts", base, "a\nb\nC");
    let a = head("left", None, vec![left.clone()], vec![]);
    for variant in 0..4 {
        let mut op = right.clone();
        let OpKind::ReplaceDecl {
            symbol,
            base_text,
            base_hash,
            ..
        } = &mut op.op
        else {
            unreachable!()
        };
        match variant {
            0 => *base_text = None,
            1 => *base_text = Some("different".into()),
            2 => *base_hash = "different".into(),
            _ => *symbol = "other".into(),
        }
        let b = head("right", None, vec![op], vec![]);
        check(&a, &b, None);
        check(&b, &a, None);
    }
    let parent = head("parent", None, vec![left.clone()], vec![]);
    let changed = head("edit", Some(&parent), vec![right], vec![]);
    for ops in [vec![], vec![left]] {
        let peer = head("peer", Some(&parent), ops, vec![]);
        check(&changed, &peer, Some(&parent));
        check(&peer, &changed, Some(&parent));
    }
}

#[test]
fn radar_filters_prior_ids_but_reports_new_sides_and_ordered_paths() {
    let ops = |text| vec![replace("z.ts", "base", text), replace("a.ts", "base", text)];
    let a = head("left", None, ops("left"), vec![]);
    let b = head("right", None, ops("right"), vec![]);
    check(&a, &b, None);
    let prior = compose_deltas_with_lca(&[&a, &b], None).conflicts;
    assert_eq!(prior.len(), 2);
    let unresolved = head("unresolved", None, vec![], prior);
    let third = head(
        "third",
        None,
        vec![replace("z.ts", "base", "third")],
        vec![],
    );
    for peer in [&a, &third] {
        check(&unresolved, peer, None);
        check(peer, &unresolved, None);
    }
}
