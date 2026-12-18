//! The watcher, not the MCP server, validates the role head, path scope and plan.
use super::*;
use vepo_project::live::team_request;

pub(super) fn submit(store: &VepoStore, delta: &str, id: &str) -> Value {
    let request = json!({"Submit":{"role":delta,"id":id}});
    match team_request(store, request) {
        Ok(team) if team["selected"][delta] == id => json!({"status":"submitted","team":team}),
        Ok(_) => json!({"status":"error","error":"watcher did not confirm selection"}),
        Err(e) => json!({"status":"error","error":format!("{e:#}")}),
    }
}

pub(super) fn retry(store: &VepoStore, args: &Value) -> Result<Value, String> {
    #[derive(Deserialize)]
    #[serde(deny_unknown_fields)]
    struct Request<'a> {
        delta: &'a str,
        delta_id: &'a str,
    }
    let Request { delta, delta_id } = Request::deserialize(args).map_err(|e| e.to_string())?;
    if delta.trim().is_empty() || !is_delta_id(delta_id) {
        return Err("expected role name and full saved Delta ID".into());
    }
    Ok(json!({"delta_id":delta_id,"submission":submit(store, delta, delta_id)}))
}

pub(super) fn status(store: &VepoStore, args: &Value) -> Result<Value, String> {
    if args.as_object().is_some_and(|a| !a.is_empty()) {
        return Err("vepo_team_status takes no arguments".into());
    }
    team_request(store, "Status").map_err(|e| format!("{e:#}"))
}
