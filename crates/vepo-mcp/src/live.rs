//! A finite MCP call owns exactly one live session.
use serde::Deserialize;
use serde_json::{json, Value};
use std::{path::Path, sync::atomic::AtomicBool};
use vepo_core::VepoStore;
use vepo_project::live::{finite, parse_snapshot, validate_jobs, Snapshot};

pub(super) fn definition() -> Value {
    let id = json!({"type":"string","pattern":"^[0-9a-f]{64}$"});
    let check = json!({"type":"object","additionalProperties":false,"required":["key","inputs","argv"],
        "properties":{
            "key":{"type":"string","pattern":"^[A-Za-z0-9._-]{1,64}$"},
            "inputs":{"type":"array","minItems":1,"maxItems":16,"uniqueItems":true,"items":id},
            "argv":{"type":"array","minItems":1,"maxItems":128,"items":{"type":"string"}},
            "installation":id,
            "sdk_build":{"type":"boolean","description":"Opt into trusted Barry SDK reuse for this frozen installation."},
            "readonly_paths":{"type":"array","maxItems":128,"items":{"type":"string"}}
        }
    });
    json!({
        "name":"vepo_live",
        "description":"Run one approved snapshot of immutable Delta IDs in private Linux FUSE diagnostics. Returns passed and events. Never captures or verifies.",
        "inputSchema":{"type":"object","additionalProperties":false,"required":["snapshot"],"properties":{
            "jobs":{"type":"integer","minimum":1,"maximum":4,"default":2},
            "snapshot":{"type":"object","additionalProperties":false,"required":["generation","checks"],"properties":{
                "generation":{"type":"integer","minimum":1},
                "checks":{"type":"array","minItems":1,"maxItems":32,"items":check}
            }}
        }}
    })
}

fn parse(args: &Value) -> Result<(usize, Snapshot), String> {
    let fields = args.as_object().ok_or("expected live arguments")?;
    if fields.keys().any(|k| k != "snapshot" && k != "jobs") {
        return Err("unknown live option".into());
    }
    let jobs = match fields.get("jobs") {
        Some(v) => v
            .as_u64()
            .and_then(|n| usize::try_from(n).ok())
            .ok_or("invalid jobs")?,
        None => 2,
    };
    validate_jobs(jobs).map_err(|e| e.to_string())?;
    let bytes = serde_json::to_vec(fields.get("snapshot").ok_or("missing snapshot")?)
        .map_err(|e| e.to_string())?;
    let snapshot = parse_snapshot(&bytes).map_err(|e| e.to_string())?;
    Ok((jobs, snapshot))
}

pub(super) fn run(
    root: &Path,
    store: &VepoStore,
    args: &Value,
    cancellation: Option<&AtomicBool>,
) -> Result<Value, String> {
    let (jobs, snapshot) = parse(args)?;
    let mut events = Vec::new();
    let mut remaining = 16 * 1024 * 1024usize;
    let passed = finite(root, store, jobs, cancellation, snapshot, |event| {
        let bytes = serde_json::to_vec(event)?;
        remaining = remaining
            .checked_sub(bytes.len() + 1)
            .ok_or_else(|| std::io::Error::other("live report too large"))?;
        events.push(serde_json::from_slice::<Value>(&bytes)?);
        Ok(())
    })
    .map_err(|e| format!("{e:#}"))?;
    Ok(json!({"passed":passed,"events":events}))
}

// A Value would silently collapse duplicate fields before dispatch, even
// "virtual":true followed by "virtual":false. Reject them during parsing.
pub(super) fn unique_params<'de, D: serde::Deserializer<'de>>(d: D) -> Result<Value, D::Error> {
    #[derive(Deserialize)]
    struct Unique(#[serde(deserialize_with = "unique_params")] Value);
    struct Visitor;
    impl<'de> serde::de::Visitor<'de> for Visitor {
        type Value = Value;
        fn expecting(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
            f.write_str("JSON with unique keys")
        }
        fn visit_unit<E>(self) -> Result<Value, E> {
            Ok(Value::Null)
        }
        fn visit_bool<E>(self, v: bool) -> Result<Value, E> {
            Ok(v.into())
        }
        fn visit_str<E>(self, v: &str) -> Result<Value, E> {
            Ok(v.into())
        }
        fn visit_i64<E>(self, v: i64) -> Result<Value, E> {
            Ok(v.into())
        }
        fn visit_u64<E>(self, v: u64) -> Result<Value, E> {
            Ok(v.into())
        }
        fn visit_f64<E>(self, v: f64) -> Result<Value, E> {
            Ok(v.into())
        }
        fn visit_map<A: serde::de::MapAccess<'de>>(self, mut map: A) -> Result<Value, A::Error> {
            let mut fields = serde_json::Map::new();
            while let Some(k) = map.next_key::<String>()? {
                if fields.contains_key(&k) {
                    return Err(serde::de::Error::custom("duplicate JSON field"));
                }
                fields.insert(k, map.next_value::<Unique>()?.0);
            }
            Ok(Value::Object(fields))
        }
        fn visit_seq<A: serde::de::SeqAccess<'de>>(self, mut seq: A) -> Result<Value, A::Error> {
            let mut values = Vec::new();
            while let Some(Unique(value)) = seq.next_element()? {
                values.push(value);
            }
            Ok(Value::Array(values))
        }
    }
    d.deserialize_any(Visitor)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn virtual_source_live_mcp_strict_finite_arguments() {
        let snapshot = json!({"generation":1,"checks":[{"key":"x","inputs":["a".repeat(64)],"argv":["true"]}]});
        let mut args = json!({"snapshot":snapshot});
        assert_eq!(parse(&args).unwrap().0, 2);
        for jobs in [json!(null), json!(0), json!(5), json!("2"), json!(2.1)] {
            args["jobs"] = jobs;
            assert!(parse(&args).is_err());
        }
        for bad in [
            json!({"snapshot":snapshot,"capture":false}),
            json!({"snapshot":[1,snapshot["checks"]]}),
            json!({"snapshot":{"generation":1,"checks":null}}),
        ] {
            assert!(parse(&bad).is_err());
        }
    }
    #[test]
    fn virtual_source_duplicate_fields_rejected_before_routing() {
        for fields in [
            r#"{"virtual":true,"\u0076irtual":false}"#,
            r#"{"checks":[{"inputs":[],"inputs":[]}]}"#,
        ] {
            let line = format!(r#"{{"method":"tools/call","params":{{"arguments":{fields}}}}}"#);
            assert!(serde_json::from_str::<crate::JsonRpcReq>(&line)
                .unwrap_err()
                .to_string()
                .contains("duplicate"));
        }
        let line = r#"{"method":"tools/call","params":{"arguments":[false,1,-1,0.5,null,"ok"]}}"#;
        assert_eq!(
            serde_json::from_str::<crate::JsonRpcReq>(line)
                .unwrap()
                .params,
            json!({"arguments":[false,1,-1,0.5,null,"ok"]})
        );
    }
}
