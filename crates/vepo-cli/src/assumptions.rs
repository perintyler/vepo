//! Unified assumption recording, line-offset-normalized replay, overlap advisories,
//! integration review (`vepo diff --integration`), and historical ancestry queries (`vepo history-query`).
//! Implements §3.4, §4.3, and §6.2 of `docs/INTERFACE_SPEC.md`.

use anyhow::Result;
use std::collections::{BTreeMap, BTreeSet};
use std::path::Path;
use vepo_core::{
    Advisories, AssumptionKind, AssumptionProvenance, AssumptionRecord, Completeness, Delta,
    ObservedView, OverlapAdvisory, ReplayOutcome, StaleAssumptionAdvisory, VepoStore,
};
use vepo_direct::{GrepOptions, VirtualView};

/// Compute line-offset-normalized digest of grep hits (`(path, trimmed_line_text)` sorted).
pub fn normalize_grep_hits_digest(hits: &[vepo_direct::GrepFileHit]) -> (String, String) {
    let mut normalized: Vec<String> = Vec::new();
    let mut total_matches = 0usize;
    let mut sample_loc = None;
    for h in hits {
        for l in &h.lines {
            if l.is_match {
                total_matches += 1;
                if sample_loc.is_none() {
                    sample_loc = Some(format!("{}:{}", h.path, l.line_number));
                }
                normalized.push(format!("{}\0{}", h.path, l.text.trim()));
            }
        }
    }
    normalized.sort();
    let mut hasher = blake3::Hasher::new();
    for item in &normalized {
        hasher.update(item.as_bytes());
        hasher.update(b"\n");
    }
    let digest = format!("blake3:{}", hasher.finalize().to_hex());
    let summary = match (total_matches, sample_loc) {
        (0, _) => "0 matches".to_string(),
        (1, Some(loc)) => format!("1 match (+{loc})"),
        (n, Some(loc)) => format!("{n} matches (e.g. {loc})"),
        (n, None) => format!("{n} matches"),
    };
    (digest, summary)
}

/// Record a complete, non-inverted, fixed-string 0-match grep assumption (unified §4.3 rule).
#[allow(dead_code)]
pub fn record_zero_match_grep_assumption(
    store: &VepoStore,
    bound_delta_id: &str,
    provenance: AssumptionProvenance,
    observed_view: ObservedView,
    query: &str,
    scope: Option<String>,
    dirty_overlay_digest: Option<String>,
) -> Result<AssumptionRecord> {
    let mut options = BTreeMap::new();
    options.insert("fixed".to_string(), serde_json::Value::Bool(true));
    let mut id_h = blake3::Hasher::new();
    id_h.update(b"vepo-assumption-v1\0");
    id_h.update(bound_delta_id.as_bytes());
    id_h.update(b"\0");
    id_h.update(query.as_bytes());
    id_h.update(b"\0");
    if let Some(ref sc) = scope {
        id_h.update(sc.as_bytes());
    }
    let assumption_id = format!("a_{}", &id_h.finalize().to_hex()[..16]);
    let (result_digest, result_summary) = normalize_grep_hits_digest(&[]);
    let rec = AssumptionRecord {
        assumption_id,
        kind: AssumptionKind::Grep,
        provenance,
        observed_view,
        bound_delta_id: bound_delta_id.to_string(),
        dirty_overlay_digest,
        query: query.to_string(),
        scope,
        options,
        completeness: Completeness::Complete,
        result_digest,
        result_summary,
        created_at: chrono::Utc::now().to_rfc3339(),
    };
    store.put_assumption(&rec)?;
    Ok(rec)
}

/// Compute `Advisories` (sibling overlaps + replayed stale assumptions) for `target_delta`.
pub fn compute_advisories(
    repo_root: &Path,
    store: &VepoStore,
    target_ref: Option<&str>,
    target_delta: &Delta,
) -> Result<Advisories> {
    let mut overlaps = Vec::new();
    let target_paths: BTreeSet<&str> = target_delta.ops.iter().map(|o| o.path.as_str()).collect();
    let target_syms: BTreeSet<&str> = target_delta.ops.iter().map(|o| o.key.as_str()).collect();

    if let Ok(refs) = store.list_refs() {
        for (sib_ref, sib_id) in refs {
            if target_ref == Some(sib_ref.as_str()) || sib_id == target_delta.id {
                continue;
            }
            if let Ok(sib_delta) = store.get_delta(&sib_id) {
                let shared_base = sib_delta.base.git_oid == target_delta.base.git_oid;
                let mut shared_paths: Vec<String> = sib_delta
                    .ops
                    .iter()
                    .map(|o| o.path.as_str())
                    .filter(|p| target_paths.contains(p))
                    .map(str::to_string)
                    .collect::<BTreeSet<_>>()
                    .into_iter()
                    .collect();
                if !shared_paths.is_empty() {
                    let shared_syms: Vec<String> = sib_delta
                        .ops
                        .iter()
                        .map(|o| o.key.as_str())
                        .filter(|k| target_syms.contains(k))
                        .map(str::to_string)
                        .collect::<BTreeSet<_>>()
                        .into_iter()
                        .collect();
                    shared_paths.sort();
                    overlaps.push(OverlapAdvisory {
                        sibling_ref: sib_ref,
                        sibling_delta_id: sib_id.0,
                        shared_base,
                        paths: shared_paths,
                        symbols: shared_syms,
                    });
                }
            }
        }
    }

    // Replay recorded assumptions against `target_delta`
    let mut stale_assumptions = Vec::new();
    if let Ok(assumptions) = store.list_assumptions(None) {
        let view = VirtualView::for_delta(repo_root, target_delta, store.cas());
        for a in assumptions {
            if store
                .is_assumption_acked(&a.assumption_id, target_delta.id.as_str())
                .unwrap_or(false)
            {
                continue;
            }
            if a.kind != AssumptionKind::Grep || a.completeness != Completeness::Complete {
                continue;
            }
            let fixed = a
                .options
                .get("fixed")
                .and_then(|v| v.as_bool())
                .unwrap_or(true);
            let opts = GrepOptions {
                fixed_strings: fixed,
                max_matches: 200,
                path_filters: a.scope.clone().into_iter().collect(),
                ..Default::default()
            };
            match view.grep_complete_with_options(&a.query, &opts) {
                Ok((hits, complete, _)) => {
                    let (after_digest, after_summary) = normalize_grep_hits_digest(&hits);
                    if !complete {
                        stale_assumptions.push(StaleAssumptionAdvisory {
                            assumption_id: a.assumption_id,
                            kind: a.kind,
                            provenance: a.provenance,
                            query: a.query,
                            scope: a.scope,
                            completeness: Completeness::Incomplete,
                            replay_outcome: ReplayOutcome::Incomplete,
                            uncertainty_reasons: vec!["replay_limit_reached".to_string()],
                            before_summary: a.result_summary,
                            after_summary,
                            introduced_by_delta_id: Some(target_delta.id.0.clone()),
                            introduced_by_ref: target_ref.map(str::to_string),
                        });
                    } else if after_digest != a.result_digest {
                        stale_assumptions.push(StaleAssumptionAdvisory {
                            assumption_id: a.assumption_id,
                            kind: a.kind,
                            provenance: a.provenance,
                            query: a.query,
                            scope: a.scope,
                            completeness: Completeness::Complete,
                            replay_outcome: ReplayOutcome::Changed,
                            uncertainty_reasons: Vec::new(),
                            before_summary: a.result_summary,
                            after_summary,
                            introduced_by_delta_id: Some(target_delta.id.0.clone()),
                            introduced_by_ref: target_ref.map(str::to_string),
                        });
                    }
                }
                Err(_) => {
                    stale_assumptions.push(StaleAssumptionAdvisory {
                        assumption_id: a.assumption_id,
                        kind: a.kind,
                        provenance: a.provenance,
                        query: a.query,
                        scope: a.scope,
                        completeness: Completeness::Incomplete,
                        replay_outcome: ReplayOutcome::Unavailable,
                        uncertainty_reasons: vec!["replay_failed".to_string()],
                        before_summary: a.result_summary,
                        after_summary: "unavailable".to_string(),
                        introduced_by_delta_id: None,
                        introduced_by_ref: None,
                    });
                }
            }
        }
    }

    Ok(Advisories {
        overlaps,
        stale_assumptions,
    })
}

/// Multi-parent integration review (`vepo diff --integration`): compares composed ops against
/// each parent to report which parent edits were retained, altered, or dropped.
pub fn compute_integration_review(store: &VepoStore, delta: &Delta) -> serde_json::Value {
    let mut parent_reports = Vec::new();
    let cand_keys: BTreeMap<(String, String), String> = delta
        .ops
        .iter()
        .map(|o| {
            (
                (o.path.clone(), o.key.clone()),
                serde_json::to_string(&o.op).unwrap_or_default(),
            )
        })
        .collect();

    for pid in &delta.parents {
        if let Ok(pdelta) = store.get_delta(pid) {
            let mut retained = Vec::new();
            let mut altered = Vec::new();
            let mut dropped = Vec::new();
            for op in &pdelta.ops {
                let id = format!("{}::{}", op.path, op.key);
                let p_ser = serde_json::to_string(&op.op).unwrap_or_default();
                match cand_keys.get(&(op.path.clone(), op.key.clone())) {
                    Some(c_ser) if c_ser == &p_ser => retained.push(id),
                    Some(_) => altered.push(id),
                    None => dropped.push(id),
                }
            }
            parent_reports.push(serde_json::json!({
                "parent_delta_id": pid.0,
                "retained": retained,
                "altered": altered,
                "dropped": dropped,
            }));
        }
    }

    serde_json::json!({
        "delta_id": delta.id.0,
        "parent_count": delta.parents.len(),
        "parents": parent_reports,
    })
}

/// Historical ancestry query (`vepo history-query`): walk retained Delta ancestry and report
/// when a literal/regex grep query's match count changed.
pub fn run_history_query(
    repo_root: &Path,
    store: &VepoStore,
    start_delta: &Delta,
    pattern: &str,
    fixed: bool,
) -> Result<Vec<serde_json::Value>> {
    let mut timeline = Vec::new();
    let mut visited = BTreeSet::new();
    let mut cur_id = Some(start_delta.id.clone());
    while let Some(id) = cur_id {
        if !visited.insert(id.0.clone()) || visited.len() > 64 {
            break;
        }
        match store.get_delta(&id) {
            Ok(d) => {
                let view = VirtualView::for_delta(repo_root, &d, store.cas());
                let opts = GrepOptions {
                    fixed_strings: fixed,
                    max_matches: 200,
                    ..Default::default()
                };
                let (hits, complete, _) = view.grep_complete_with_options(pattern, &opts)?;
                let count: usize = hits.iter().map(|h| h.match_count).sum();
                timeline.push(serde_json::json!({
                    "delta_id": d.id.0,
                    "message": d.provenance.message,
                    "matches": count,
                    "complete": complete,
                }));
                cur_id = d.parents.first().cloned();
            }
            Err(_) => {
                timeline.push(serde_json::json!({
                    "delta_id": id.0,
                    "status": "unknown",
                }));
                break;
            }
        }
    }
    Ok(timeline)
}
