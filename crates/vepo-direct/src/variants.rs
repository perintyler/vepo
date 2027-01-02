//! Guarded authoring of independent alternatives against one source.
use crate::literal;
use anyhow::{ensure, Context, Result};
use serde::{
    de::{value::MapAccessDeserializer, MapAccess, Visitor},
    Deserialize, Deserializer,
};
use std::{
    collections::{HashMap, HashSet},
    path::Path,
};
use vepo_core::{Delta, HashId, Provenance, VepoStore};

// Derived structs also accept positional arrays. Require maps at both levels
// without converting through Value, which would discard duplicate keys.
struct Object<T>(T);

impl<'de, T: Deserialize<'de>> Deserialize<'de> for Object<T> {
    fn deserialize<D: Deserializer<'de>>(d: D) -> Result<Self, D::Error> {
        struct Map<T>(std::marker::PhantomData<T>);
        impl<'de, T: Deserialize<'de>> Visitor<'de> for Map<T> {
            type Value = Object<T>;
            fn expecting(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
                f.write_str("a JSON object")
            }
            fn visit_map<A: MapAccess<'de>>(self, map: A) -> Result<Self::Value, A::Error> {
                T::deserialize(MapAccessDeserializer::new(map)).map(Object)
            }
        }
        d.deserialize_map(Map(std::marker::PhantomData))
    }
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Request {
    name: String,
    edits: Vec<Object<literal::Edit>>,
}

/// A named alternative decoded from a strict object containing literal edits.
#[derive(Deserialize)]
#[serde(transparent)]
pub struct Variant {
    inner: Object<Request>,
}

fn validate_name(name: &str) -> Result<()> {
    vepo_core::validate_ref_name(name).map_err(|why| anyhow::anyhow!("invalid delta name: {why}"))
}

fn check_source(from: &str, expected: &str) -> Result<()> {
    ensure!(!from.is_empty(), "expected a source ref or Delta ID");
    ensure!(
        expected.len() == vepo_core::DELTA_ID_LEN
            && expected
                .bytes()
                .all(|b| matches!(b, b'0'..=b'9' | b'a'..=b'f')),
        "--expected-delta-id requires a full lowercase 64-character hexadecimal Delta ID"
    );
    Ok(())
}

type Children = Vec<(String, Delta)>;

fn with_variants<T>(
    root: &Path,
    from: &str,
    expected: &str,
    requests: Vec<Variant>,
    actor: &str,
    retain_group: bool,
    publish: impl FnOnce(&VepoStore, &HashId, Children) -> Result<T>,
) -> Result<T> {
    check_source(from, expected)?;
    ensure!(!requests.is_empty(), "expected at least one variant");
    ensure!(
        !retain_group || requests.len() <= 4096,
        "a retained group holds at most 4096 variants"
    );
    let mut names = HashSet::new();
    for request in &requests {
        let Object(request) = &request.inner;
        validate_name(&request.name)?;
        ensure!(
            names.insert(&request.name),
            "duplicate variant: {}",
            request.name
        );
        ensure!(
            !request.edits.is_empty(),
            "empty edits for variant {}",
            request.name
        );
    }

    let store = VepoStore::open(root)?;
    // Prepared blobs must remain live through the commit, including while
    // other children are being lifted. The store rechecks the source there.
    let _guard = store.acquire_pub_lock()?;
    let parent = literal::resolve(&store, from, Some(expected))?;
    if from.len() == vepo_core::DELTA_ID_LEN && from.bytes().all(|b| b.is_ascii_hexdigit()) {
        ensure!(
            from.eq_ignore_ascii_case(parent.id.as_str()),
            "a Delta ref shadows immutable input ID {from}"
        );
    }
    ensure!(!parent.has_conflicts(), "unresolved conflicts in {from}");
    let prepare = || -> Result<_> {
        let first = &requests[0].inner.0.name;
        let context = || format!("preparing variant {first}");
        let repo = literal::variant_repo(root, &parent).with_context(context)?;
        let mut prepare_child =
            literal::variant_preparer(&repo, &store, &parent).with_context(context)?;
        let mut children = Vec::with_capacity(requests.len());
        for request in requests {
            let Object(Request { name, edits }) = request.inner;
            let child = prepare_child(
                edits.into_iter().map(|Object(edit)| edit).collect(),
                Provenance::new(actor, format!("fork variant {name}")),
            )
            .with_context(|| format!("preparing variant {name}"))?;
            children.push((name, child));
        }
        Ok(children)
    };
    let children = if retain_group {
        vepo_lift::ts_lift::with_variant_cache(prepare)
    } else {
        prepare()
    }?;
    publish(&store, &parent.id, children)
}

/// Prepare each variant against the same parent and publish all new refs atomically.
pub fn fork(
    root: &Path,
    from: &str,
    expected: &str,
    requests: Vec<Variant>,
    actor: &str,
    before_publish: impl FnOnce(),
) -> Result<Children> {
    with_variants(
        root,
        from,
        expected,
        requests,
        actor,
        false,
        |store, parent, children| {
            before_publish();
            store.put_variants(from, parent, &children)?;
            Ok(children)
        },
    )
}

/// Retain a group without claiming any destination names. Return its full ID.
pub fn retain(
    root: &Path,
    from: &str,
    expected: &str,
    requests: Vec<Variant>,
    actor: &str,
    before_publish: impl FnOnce(),
) -> Result<String> {
    with_variants(
        root,
        from,
        expected,
        requests,
        actor,
        true,
        |store, parent, children| {
            before_publish();
            Ok(store.store_variant_group(from, parent, &children)?)
        },
    )
}

/// Publish exactly the requested children in order, optionally renaming a single destination.
/// The store rechecks the parent and claims names in one transaction.
pub fn promote(
    root: &Path,
    group: &str,
    from: &str,
    expected: &str,
    names: Vec<String>,
    mut destination: Option<String>,
    before_publish: impl FnOnce(),
) -> Result<Children> {
    if let Some(name) = &destination {
        ensure!(names.len() == 1, "--as requires exactly one variant");
        validate_name(name)?;
    }
    ensure!(!names.is_empty(), "expected at least one variant");
    ensure!(
        names.len() <= 4096,
        "a retained group holds at most 4096 variants"
    );
    check_source(from, expected)?;
    let mut requested = HashSet::new();
    for name in &names {
        ensure!(
            requested.insert(name.as_str()),
            "unknown or repeated variant: {name}"
        );
    }
    let store = VepoStore::open(root)?;
    let _guard = store.acquire_pub_lock()?;
    let (parent, rows) =
        store.load_variant_group_matching(group, |name| requested.contains(name))?;
    ensure!(
        parent.as_str() == expected,
        "--expected-delta-id must match the retained parent {}",
        parent.as_str()
    );
    let mut choices: HashMap<_, _> = rows.into_iter().collect();
    let mut selected = Vec::with_capacity(names.len());
    for name in names {
        let child = choices
            .remove(&name)
            .with_context(|| format!("unknown or repeated variant: {name}"))?;
        selected.push((destination.take().unwrap_or(name), child));
    }
    before_publish();
    store.put_variants(from, &parent, &selected)?;
    Ok(selected)
}
