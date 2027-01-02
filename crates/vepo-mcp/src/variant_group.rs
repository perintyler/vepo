//! Retain and inspect alternatives. Only guarded promotion claims new refs.
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use std::path::Path;
use vepo_core::{DeltaId, VepoStore};
use vepo_direct::variants;

pub(super) fn definition() -> Value {
    let id = json!({"type":"string","pattern":"^[0-9a-f]{64}$"});
    let item = json!({"type":"string","minLength":1});
    let edit = json!({
        "type":"object","additionalProperties":false,"required":["path"],
        "properties":{"path":item,"expected_digest":{"type":"string"},"content":{"type":"string"},
            "replace":{"type":"string"},"with":{"type":"string"},"all":{"type":"boolean"}},
        "oneOf":[
            {"required":["content"],"properties":{"replace":false,"with":false,"all":{"const":false}}},
            {"required":["replace","with"],"properties":{"content":false}}
        ]
    });
    let variant = json!({
        "type":"object","additionalProperties":false,"required":["name","edits"],
        "properties":{"name":item,"edits":{"type":"array","minItems":1,"items":edit}}
    });
    json!({
        "name":"vepo_variant_group",
        "description":"Retain alternatives from one pinned source without creating refs. List groups (default limit 100), show choices, or read_batch up to 4096 name/path pairs. Promote selected names to new refs, optionally renaming one via destination. Retain and promote require from and expected_delta_id. Replies are limited to 1 MiB of compact JSON.",
        "inputSchema":{"type":"object","additionalProperties":false,"required":["action"],"properties":{
            "action":{"type":"string","enum":["list","show","read_batch","retain","promote"]},
            "after":id,
            "limit":{"type":"integer","minimum":1,"maximum":1000},
            "group":id,
            "names":{"type":"array","minItems":1,"maxItems":4096,"uniqueItems":true,"items":item},
            "paths":{"type":"array","minItems":1,"maxItems":4096,"items":item},
            "from":item,
            "expected_delta_id":id,
            "variants":{"type":"array","minItems":1,"maxItems":4096,"items":variant},
            "destination":item
        },
        "oneOf":[
            {"additionalProperties":false,"properties":{"action":{"const":"list"},"after":true,"limit":true}},
            {"additionalProperties":false,"properties":{"action":{"const":"show"},"group":true},
             "required":["group"]},
            {"additionalProperties":false,"properties":{"action":{"const":"read_batch"},"group":true,"names":true,"paths":true},
             "required":["group","names","paths"]},
            {"additionalProperties":false,"properties":{"action":{"const":"retain"},"from":true,"expected_delta_id":true,"variants":true},
             "required":["from","expected_delta_id","variants"]},
            {"additionalProperties":false,"properties":{"action":{"const":"promote"},"group":true,"from":true,"expected_delta_id":true,"names":true,"destination":true},
             "required":["group","from","expected_delta_id","names"],
             "if":{"required":["destination"]},"then":{"properties":{"names":{"maxItems":1}}}}
        ]}
    })
}

#[derive(Deserialize)]
#[serde(tag = "action", rename_all = "snake_case", deny_unknown_fields)]
enum Request {
    List {
        #[serde(default, deserialize_with = "optional_string")]
        after: Option<String>,
        #[serde(default = "default_limit")]
        limit: usize,
    },
    Show {
        group: String,
    },
    ReadBatch {
        group: String,
        names: Vec<String>,
        paths: Vec<String>,
    },
    Retain {
        from: String,
        expected_delta_id: String,
        variants: Vec<variants::Variant>,
    },
    Promote {
        group: String,
        from: String,
        expected_delta_id: String,
        names: Vec<String>,
        #[serde(default, deserialize_with = "optional_string")]
        destination: Option<String>,
    },
}

// Omission is valid. Explicit null is not a cursor or destination.
fn optional_string<'de, D: serde::Deserializer<'de>>(d: D) -> Result<Option<String>, D::Error> {
    String::deserialize(d).map(Some)
}

fn default_limit() -> usize {
    100
}

#[derive(Serialize)]
struct Group {
    group: String,
    delta_id: DeltaId,
}

#[derive(Serialize)]
struct Page {
    groups: Vec<Group>,
    next_after: Option<String>,
}

#[derive(Serialize)]
struct Variant {
    name: String,
    delta_id: DeltaId,
}

#[derive(Serialize)]
struct Retained<'a> {
    group: &'a str,
    from: &'a str,
    delta_id: &'a str,
    count: usize,
}

#[derive(Serialize)]
struct Details<'a> {
    #[serde(skip_serializing_if = "Option::is_none")]
    from: Option<&'a str>,
    group: String,
    delta_id: DeltaId,
    variants: Vec<Variant>,
}

pub(super) fn run(root: &Path, args: &Value) -> Result<Value, String> {
    // Errors can quote caller-supplied actions, names and paths. Keep even
    // worst-case JSON escaping of those messages well below the reply limit.
    execute(root, args).map_err(|message| {
        if message.len() > 4096 {
            "variant group request failed (error message too large)".to_owned()
        } else {
            message
        }
    })
}

fn execute(root: &Path, args: &Value) -> Result<Value, String> {
    match Request::deserialize(args).map_err(|e| e.to_string())? {
        Request::List { after, limit } => {
            let store = VepoStore::open_repo_readonly(root).map_err(|e| e.to_string())?;
            let rows = store
                .list_variant_groups(after.as_deref(), limit)
                .map_err(|e| e.to_string())?;
            let next_after = rows
                .last()
                .filter(|_| rows.len() == limit)
                .map(|(id, _)| id.clone());
            let groups = rows
                .into_iter()
                .map(|(group, delta_id)| Group { group, delta_id })
                .collect();
            bounded(&Page { groups, next_after })
        }
        Request::Show { group } => {
            let store = VepoStore::open_repo_readonly(root).map_err(|e| e.to_string())?;
            let (delta_id, children) = {
                let _guard = store.acquire_pub_lock().map_err(|e| e.to_string())?;
                store
                    .load_variant_group(&group)
                    .map_err(|e| e.to_string())?
            };
            let variants = children
                .into_iter()
                .map(|(name, child)| Variant {
                    name,
                    delta_id: child.id,
                })
                .collect();
            bounded(&Details {
                from: None,
                group,
                delta_id,
                variants,
            })
        }
        Request::ReadBatch {
            group,
            names,
            paths,
        } => {
            let batch = vepo_direct::read_batch::group(root, group, names, paths)
                .map_err(|e| format!("{e:#}"))?;
            bounded(&batch)
        }
        Request::Retain {
            from,
            expected_delta_id,
            variants,
        } => {
            // All generated IDs are 64 lowercase hex digits. Reserve that exact
            // serialized space before publishing, then fill in only the ID.
            let mut receipt = bounded(&Retained {
                group: PLACEHOLDER,
                from: &from,
                delta_id: &expected_delta_id,
                count: variants.len(),
            })?;
            let group = variants::retain(root, &from, &expected_delta_id, variants, "mcp", || {})
                .map_err(|e| format!("{e:#}"))?;
            receipt["group"] = Value::String(group);
            Ok(receipt)
        }
        Request::Promote {
            group,
            from,
            expected_delta_id,
            names,
            destination,
        } => {
            if !(1..=4096).contains(&names.len()) {
                return Err("promote requires 1 through 4096 names".into());
            }
            if destination.is_some() && names.len() != 1 {
                return Err("destination requires exactly one variant".into());
            }
            // The shared publisher returns the requested order and only
            // substitutes destination for a single name. Include JSON escaping
            // of every returned name in this preflight, even for a rename.
            let mut receipt = bounded(&Details {
                group: group.clone(),
                from: Some(&from),
                delta_id: vepo_core::HashId(expected_delta_id.clone()),
                variants: names
                    .iter()
                    .map(|name| Variant {
                        name: destination.as_ref().unwrap_or(name).clone(),
                        delta_id: vepo_core::HashId(PLACEHOLDER.into()),
                    })
                    .collect(),
            })?;
            let selected = variants::promote(
                root,
                &group,
                &from,
                &expected_delta_id,
                names,
                destination,
                || {},
            )
            .map_err(|e| format!("{e:#}"))?;
            for (index, (_, child)) in selected.into_iter().enumerate() {
                receipt["variants"][index]["delta_id"] = Value::String(child.id.0);
            }
            Ok(receipt)
        }
    }
}

const PLACEHOLDER: &str = "0000000000000000000000000000000000000000000000000000000000000000";
const MAX_RESULT: usize = 1024 * 1024;

// A fixed slice stops serialization at the limit, including escaping and binary
// byte arrays, before allocating a JSON Value for each returned byte.
fn bounded(result: &impl Serialize) -> Result<Value, String> {
    let mut bytes = vec![0; MAX_RESULT];
    let mut writer = bytes.as_mut_slice();
    serde_json::to_writer(&mut writer, result).map_err(|e| {
        if e.io_error_kind() == Some(std::io::ErrorKind::WriteZero) {
            "variant group reply exceeds 1 MiB of compact JSON".to_owned()
        } else {
            e.to_string()
        }
    })?;
    let len = MAX_RESULT - writer.len();
    serde_json::from_slice(&bytes[..len]).map_err(|e| e.to_string())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn oversized_error_does_not_echo_the_request() {
        let args = json!({"action":"x".repeat(MAX_RESULT)});
        let error = run(Path::new("."), &args).unwrap_err();
        assert_eq!(
            error,
            "variant group request failed (error message too large)"
        );
    }

    #[test]
    fn receipt_preflight_counts_escaped_names_before_opening_a_store() {
        let quoted = "\"".repeat(MAX_RESULT / 2);
        let root = Path::new("missing-variant-group-repo");
        let mut promotion = json!({"action":"promote","from":"base","expected_delta_id":PLACEHOLDER,
            "group":PLACEHOLDER,"names":[quoted]});
        assert!(run(root, &promotion).unwrap_err().contains("1 MiB"));
        promotion["names"] = json!(["choice"]);
        promotion["destination"] = json!(quoted);
        assert!(run(root, &promotion).unwrap_err().contains("1 MiB"));
        let retain = json!({"action":"retain","from":quoted,"expected_delta_id":PLACEHOLDER,
            "variants":[{"name":"choice","edits":[{"path":"file","content":"value"}]}]});
        assert!(run(root, &retain).unwrap_err().contains("1 MiB"));
    }

    #[test]
    fn strict_action_fields() {
        for args in [
            json!({"action":"list","after":null}),
            json!({"action":"list","limit":null}),
            json!({"action":"list","group":"a"}),
            json!({"action":"show","group":"a","limit":1}),
            json!({"action":"read_batch","group":"a","names":["n"]}),
            json!({"action":"retain","from":"base","variants":[]}),
            json!({"action":"promote","group":"a","from":"base","expected_delta_id":"b","names":["n"],"destination":null}),
            json!({"action":"drop","group":"a"}),
        ] {
            assert!(Request::deserialize(&args).is_err(), "{args}");
        }
    }

    #[test]
    fn compact_json_limit_includes_quotes_and_binary_expansion() {
        let text = "x".repeat(MAX_RESULT - 2);
        assert_eq!(bounded(&text).unwrap().as_str(), Some(text.as_str()));
        assert!(bounded(&(text + "x")).unwrap_err().contains("1 MiB"));
        assert!(bounded(&vec![255u8; MAX_RESULT / 4])
            .unwrap_err()
            .contains("1 MiB"));
    }
}
