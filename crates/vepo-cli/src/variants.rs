//! Each alternative sees the same source. Only the final transaction claims names.
use anyhow::{ensure, Context, Result};
use serde::{
    de::{value::MapAccessDeserializer, MapAccess, Visitor},
    Deserialize, Deserializer,
};
use std::{
    collections::{HashMap, HashSet},
    fs, io,
    path::Path,
};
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

pub fn fork(
    root: &Path,
    from: &str,
    expected: &HashId,
    file: &str,
    retain_group: bool,
    json: bool,
) -> Result<()> {
    // Never hold a store lock while waiting for the client to send input.
    let requests: Vec<Object<Variant>> = if file == "-" {
        serde_json::from_reader(io::stdin().lock())
    } else {
        let input = fs::read(file).with_context(|| format!("cannot read variants file {file}"))?;
        serde_json::from_slice(&input)
    }
    .context("--variants expects a JSON array of objects with name and edits")?;
    ensure!(!requests.is_empty(), "expected at least one variant");
    ensure!(
        !retain_group || requests.len() <= 4096,
        "a retained group holds at most 4096 variants"
    );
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
        let prepare = || -> Result<_> {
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
            Ok(children)
        };
        let children = if retain_group {
            vepo_lift::ts_lift::with_variant_cache(prepare)
        } else {
            prepare()
        }?;
        super::test_publish_barrier("fork-variants");
        if retain_group {
            let group = store.store_variant_group(from, expected, &children)?;
            drop(_guard);
            if json {
                println!(
                    "{}",
                    serde_json::json!({"group": group, "from": from, "delta_id": expected, "count": children.len()})
                );
            } else {
                println!("Retained {} alternatives in group {group}", children.len());
            }
            return Ok(());
        }
        store.put_variants(from, expected, &children)?;
        children
    };

    if json {
        let variants = receipts(&children);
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

fn receipts(children: &[(String, vepo_core::Delta)]) -> Vec<serde_json::Value> {
    children
        .iter()
        .map(|(name, child)| serde_json::json!({"name": name, "delta_id": child.id}))
        .collect()
}

#[derive(clap::Subcommand)]
pub enum Command {
    /// List retained groups and their parent Delta IDs in group ID order.
    List {
        /// Start strictly after this full group ID.
        #[arg(long, value_name = "FULL")]
        after: Option<String>,
        /// Maximum groups per page. Continue from the last group ID on a full page.
        #[arg(long, default_value_t = 100, value_name = "N", value_parser = clap::value_parser!(u16).range(1..=1000))]
        limit: u16,
        #[arg(long)]
        json: bool,
    },
    /// Read a file from a retained choice without creating a ref.
    Read {
        group: String,
        name: String,
        path: String,
        /// Include the full child ID, UTF-8 content and executable bit.
        #[arg(long)]
        json: bool,
    },
    /// Read regular files from retained choices as JSON, sending identical content once.
    ReadBatch {
        group: String,
        /// Retained name. Repeat to compare choices in the requested order.
        #[arg(long = "name", value_name = "NAME", required = true)]
        names: Vec<String>,
        /// Canonical repository-relative file names shared by all choices.
        #[arg(required = true, value_name = "PATH")]
        paths: Vec<String>,
    },
    /// Run a trusted diagnostic on selected choices in order. Prints JSON without promotion.
    Compare {
        group: String,
        #[arg(long = "name", value_name = "NAME", required = true)]
        names: Vec<String>,
        #[arg(last = true, required = true)]
        command: Vec<String>,
    },
    /// List retained names and IDs. These IDs become ordinary revisions on promotion.
    Show {
        group: String,
        #[arg(long)]
        json: bool,
    },
    /// Create fresh refs together for selected names. The group remains available.
    Promote {
        group: String,
        /// Source ref or immutable ID to check again in the publication transaction.
        #[arg(long)]
        from: String,
        /// Full Delta ID of the retained parent.
        #[arg(long, value_name = "FULL")]
        expected_delta_id: String,
        #[arg(required = true, value_name = "NAME")]
        names: Vec<String>,
        /// Use a fresh destination ref for one selected variant without changing its ID.
        #[arg(long = "as", value_name = "FRESH")]
        destination: Option<String>,
        #[arg(long)]
        json: bool,
    },
    /// Delete a retained group and release its parent pin. Published refs are unchanged.
    Drop {
        group: String,
        #[arg(long)]
        json: bool,
    },
}

pub fn run(root: &Path, command: Command) -> Result<()> {
    match command {
        Command::List { after, limit, json } => {
            let store = VepoStore::open_repo_readonly(root)?;
            let limit = usize::from(limit);
            let rows = store.list_variant_groups(after.as_deref(), limit)?;
            if json {
                let groups: Vec<_> = rows
                    .iter()
                    .map(|(group, parent)| serde_json::json!({"group":group, "delta_id":parent}))
                    .collect();
                // A full page may be the last. The next request can return an empty page.
                let next_after = rows
                    .last()
                    .filter(|_| rows.len() == limit)
                    .map(|(id, _)| id);
                println!(
                    "{}",
                    serde_json::json!({"groups":groups, "next_after":next_after})
                );
            } else {
                for (group, parent) in rows {
                    println!("{group}\t{}", parent.as_str());
                }
            }
        }
        Command::Read {
            group,
            name,
            path,
            json,
        } => {
            use std::io::Write;
            let store = VepoStore::open_repo_readonly(root)?;
            let (id, bytes, executable) = {
                // Keep the parent and its blobs live through projection, even
                // if a concurrent drop releases the group's pin.
                let _guard = store.acquire_pub_lock()?;
                let (_, rows) = store.load_variant_group_matching(&group, |n| n == name)?;
                let (_, child) = rows
                    .into_iter()
                    .next()
                    .with_context(|| format!("unknown variant: {name}"))?;
                let view = vepo_direct::VirtualView::for_delta(root, &child, store.cas());
                let (bytes, executable) = view.read_file(&path)?.context("file not found")?;
                (child.id, bytes, executable)
            };
            if json {
                println!(
                    "{}",
                    serde_json::json!({"group":group,"name":name,"delta_id":id,"path":path,"content":std::str::from_utf8(&bytes)?,"executable":executable})
                );
            } else {
                io::stdout().lock().write_all(&bytes)?;
            }
        }
        Command::ReadBatch {
            group,
            names,
            paths,
        } => crate::read_batch::run_group(root, group, names, paths)?,
        Command::Compare {
            group,
            names,
            command,
        } => compare(root, group, names, command)?,
        Command::Show { group, json } => {
            let store = VepoStore::open_repo_readonly(root)?;
            let (parent, children) = {
                let _guard = store.acquire_pub_lock()?;
                store.load_variant_group(&group)?
            };
            if json {
                println!(
                    "{}",
                    serde_json::json!({"group":group, "delta_id":parent, "variants":receipts(&children)})
                );
            } else {
                println!("Group {group} from {}", parent.as_str());
                for (name, child) in children {
                    println!("{name}\t{}", child.id.as_str());
                }
            }
        }
        Command::Promote {
            group,
            from,
            expected_delta_id,
            names,
            mut destination,
            json,
        } => {
            if let Some(name) = &destination {
                ensure!(names.len() == 1, "--as requires exactly one variant");
                super::validate_delta_name(name)?;
            }
            let store = VepoStore::open(root)?;
            let (parent, selected) = {
                let _guard = store.acquire_pub_lock()?;
                let (parent, rows) = store.load_variant_group(&group)?;
                ensure!(
                    parent.as_str() == expected_delta_id,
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
                super::test_publish_barrier("fork-variants");
                store.put_variants(&from, &parent, &selected)?;
                (parent, selected)
            };
            if json {
                println!(
                    "{}",
                    serde_json::json!({"group":group, "from":from, "delta_id":parent, "variants":receipts(&selected)})
                );
            } else {
                for (name, child) in selected {
                    println!("Promoted `{name}` ({})", child.id.short());
                }
            }
        }
        Command::Drop { group, json } => {
            VepoStore::open(root)?.drop_variant_group(&group)?;
            if json {
                println!("{}", serde_json::json!({"group":group,"dropped":true}));
            } else {
                println!("Dropped group {group}");
            }
        }
    }
    Ok(())
}

fn compare(root: &Path, group: String, names: Vec<String>, command: Vec<String>) -> Result<()> {
    let cfg = super::VepoConfig::load_checked(root)?;
    super::require_private_backend(&cfg.backend)?;
    let mut requested = HashSet::new();
    for name in &names {
        ensure!(requested.insert(name.as_str()), "duplicate variant: {name}");
    }
    let store = VepoStore::open(root)?;
    // Start with no ref lookups. Even a full parent ID can also be a ref name.
    let (_, pins) = store.retain_inputs(&[])?;
    let (parent_delta_id, candidates) = {
        let _guard = store.acquire_pub_lock()?;
        let (parent, rows) =
            store.load_variant_group_matching(&group, |n| requested.contains(n))?;
        let mut children: HashMap<_, _> = rows.into_iter().collect();
        let mut candidates = Vec::with_capacity(names.len());
        for name in &names {
            let child = children
                .remove(name)
                .with_context(|| format!("unknown variant: {name}"))?;
            candidates.push((None, child));
        }
        // Retained choices inherit all CAS references from this parent. Keep it
        // through execution even if the group is dropped, without storing children.
        pins.keep(&store.get_delta(&parent)?)?;
        (parent, candidates)
    };
    let (comparison, stats) = super::verify_engine::run_compare_with_stats(
        root,
        &store,
        &pins,
        &cfg,
        &candidates,
        false,
        None,
        &command,
    )?;
    drop(pins);
    println!(
        "{}",
        serde_json::json!({
            "group": group,
            "parent_delta_id": parent_delta_id,
            "names": names,
            "comparison": comparison,
            "stats": {
                "total_cells": stats.total_cells,
                "executed_cells": stats.executed_cells,
                "deduplicated_cells": stats.deduplicated_cells,
                "conflict_cells": stats.conflict_cells,
            },
        })
    );
    Ok(())
}
