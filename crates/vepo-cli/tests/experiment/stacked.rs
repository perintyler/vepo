use super::*;

#[test]
fn composition_respects_a_descendant_reverting_its_ancestor() {
    let repo = Repo::new();
    repo.vepo(&["fork", "alpha", "revert"]);
    repo.vepo(&[
        "edit",
        "revert",
        "mode",
        "--replace",
        "first",
        "--with",
        "off",
    ]);
    let result: Value = serde_json::from_str(&repo.vepo(&[
        "experiment",
        "alpha",
        "revert",
        "--",
        "sh",
        "-c",
        r#"test "$(cat mode)" = off"#,
    ]))
    .unwrap();
    let rows = &result["rows"];
    assert_eq!(by_mask(rows, 1)["check"]["outcome"], "fail");
    for mask in [0, 2, 3] {
        assert_eq!(by_mask(rows, mask)["check"]["outcome"], "pass", "{result}");
    }
    assert_eq!(
        result["dependencies"],
        json!([{"passing":3,"failing":1,"removed":2}])
    );
}
