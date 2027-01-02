//! Each alternative sees the same source. Only the final transaction claims names.
use anyhow::{ensure, Context, Result};
use serde::{
    de::{value::MapAccessDeserializer, MapAccess, Visitor},
    Deserialize, Deserializer,
};
use std::{collections::HashSet, fs, io, path::Path};
use vepo_core::{HashId, Provenance, VepoStore};
use vepo_direct::literal;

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
struct Variant {
    name: String,
    edits: Vec<Object<literal::Edit>>,
}

pub fn fork(root: &Path, from: &str, expected: &HashId, file: &str, json: bool) -> Result<()> {
    // Never hold a store lock while waiting for the client to send input.
    let requests: Vec<Object<Variant>> = if file == "-" {
        serde_json::from_reader(io::stdin().lock())
    } else {
        let input = fs::read(file).with_context(|| format!("cannot read variants file {file}"))?;
        serde_json::from_slice(&input)
    }
    .context("--variants expects a JSON array of objects with name and edits")?;
    ensure!(!requests.is_empty(), "expected at least one variant");
    let mut names = HashSet::new();
    for Object(request) in &requests {
        super::validate_delta_name(&request.name)?;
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

    let children = {
        let store = VepoStore::open(root)?;
        // Prepared blobs must remain live through the commit, including while
        // other children are being lifted. The store rechecks the source there.
        let _guard = store.acquire_pub_lock()?;
        let parent = literal::resolve(&store, from, Some(expected.as_str()))?;
        ensure!(!parent.has_conflicts(), "unresolved conflicts in {from}");
        let mut children = Vec::with_capacity(requests.len());
        for Object(Variant { name, edits }) in requests {
            let child = literal::prepare_variant(
                &store,
                root,
                &parent,
                edits.into_iter().map(|Object(edit)| edit).collect(),
                Provenance::new("cli", format!("fork variant {name}")),
            )
            .with_context(|| format!("preparing variant {name}"))?;
            children.push((name, child));
        }
        super::test_publish_barrier("fork-variants");
        store.put_variants(from, expected, &children)?;
        children
    };

    if json {
        let variants: Vec<_> = children
            .iter()
            .map(|(name, child)| serde_json::json!({"name":name, "delta_id":child.id}))
            .collect();
        println!(
            "{}",
            serde_json::json!({"from":from, "delta_id":expected, "variants":variants})
        );
    } else {
        for (name, child) in children {
            println!("Forked `{from}` -> `{name}` ({})", child.id.short());
        }
    }
    Ok(())
}
