use serde::Deserialize;
use std::collections::HashSet;
use std::io::Read;
use std::path::{Path, PathBuf};

use vepo_project::compute::{ComputePlan, InputSpec};

const MAX_BYTES: usize = 64 * 1024;

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub(crate) struct Plan {
    pub(super) groups: Vec<Vec<String>>,
    #[serde(default, deserialize_with = "present")]
    pub(super) target_ref: Option<String>,
    #[serde(default, deserialize_with = "present")]
    pub(super) target_oid: Option<String>,
    #[serde(default)]
    pub(super) watch_refs: bool,
    /// Only changes the response shape, never the check or its identity.
    #[serde(default)]
    pub(super) compact_reports: bool,
    /// Extra private checks allowed for each failing combination.
    #[serde(default, deserialize_with = "present")]
    pub(crate) isolate_budget: Option<usize>,
    #[serde(default)]
    pub(crate) command: Vec<String>,
    #[serde(default, deserialize_with = "crate::verify::virtual_plan")]
    pub(crate) virtual_compute: Option<ComputePlan>,
    #[serde(default, deserialize_with = "present")]
    pub(crate) selected_compute: Option<ComputePlan>,
    /// Scheduling only. Independent candidates may share an execution profile.
    #[serde(default, deserialize_with = "present")]
    pub(super) selected_jobs: Option<usize>,
    /// Native commands can read the host. The plan author must trust them
    /// to depend only on the declared inputs and toolchain.
    #[serde(default)]
    pub(super) trusted_selected: bool,
    #[serde(default)]
    pub(super) inputs: Vec<PathBuf>,
}

// Absent fields default to None, but explicit null is a configuration error.
fn present<'de, D: serde::Deserializer<'de>, T: Deserialize<'de>>(
    de: D,
) -> Result<Option<T>, D::Error> {
    T::deserialize(de).map(Some)
}

pub(super) fn load(path: &Path) -> Result<Plan, String> {
    if !path.is_absolute() {
        return Err("integration plan path must be absolute".into());
    }
    let file = std::fs::File::open(path).map_err(|e| format!("reading {}: {e}", path.display()))?;
    read_plan(file)
}

fn read_plan(reader: impl Read) -> Result<Plan, String> {
    let mut bytes = Vec::new();
    reader
        .take(MAX_BYTES as u64 + 1)
        .read_to_end(&mut bytes)
        .map_err(|e| e.to_string())?;
    if bytes.len() > MAX_BYTES {
        return Err("integration plan exceeds 64 KiB".into());
    }
    // Deserialize directly into Plan so duplicate fields cannot overwrite earlier values.
    let mut plan: Plan = serde_json::from_slice(&bytes).map_err(|e| e.to_string())?;
    if let Some(compute) = &mut plan.selected_compute {
        // Bind the actual executable even when the author lists no auxiliary tools.
        for step in &mut compute.steps {
            if let Some(exe) = step.command.first() {
                if !step.toolchain.binaries.contains(exe) {
                    step.toolchain.binaries.push(exe.clone());
                }
            }
        }
    }
    plan.validate()?;
    // Files outside the view are observed by the session, but not
    // controlled by the compute runner. Never share those executions.
    if !plan.inputs.is_empty() {
        if let Some(compute) = plan
            .virtual_compute
            .as_mut()
            .or(plan.selected_compute.as_mut())
        {
            for step in &mut compute.steps {
                step.cacheable = false;
            }
        }
    }
    Ok(plan)
}

impl Plan {
    fn validate(&self) -> Result<(), String> {
        if !(1..=32).contains(&self.groups.len()) {
            return Err("expected 1 to 32 integration groups".into());
        }
        if self.trusted_selected != self.selected_compute.is_some() {
            return Err("selected_compute requires trusted_selected: true and vice versa".into());
        }
        if self
            .selected_jobs
            .is_some_and(|jobs| !self.trusted_selected || !(1..=4).contains(&jobs))
        {
            return Err(
                "selected_jobs requires trusted selected_compute and 1 to 4 workers".into(),
            );
        }
        if self.virtual_compute.is_some() && self.selected_compute.is_some() {
            return Err("expected only one compute mode".into());
        }
        let compute = self
            .virtual_compute
            .as_ref()
            .or(self.selected_compute.as_ref());
        if self.isolate_budget.is_some_and(|budget| {
            !(1..=256).contains(&budget)
                || !(2..=16).contains(&self.groups.len())
                || compute.is_some()
        }) {
            return Err(
                "isolate_budget requires 1 to 256 extra attempts per failing combination, \
                 a private command and 2 to 16 groups"
                    .into(),
            );
        }
        let mut names = HashSet::new();
        let mut count = 1;
        let limit = if compute.is_some() { 32 } else { 16 };
        for group in &self.groups {
            if group.is_empty() || group.len() > limit / count {
                return Err(format!(
                    "expected nonempty groups and at most {limit} combinations"
                ));
            }
            count *= group.len();
            for name in group {
                crate::validate_output_name(name)?;
                vepo_core::validate_ref_name(name)?;
                if name.starts_with('-') || !names.insert(name) {
                    return Err(format!(
                        "invalid or repeated integration Delta name: {name}"
                    ));
                }
            }
        }
        match (self.target_ref.as_deref(), self.target_oid.as_deref()) {
            (Some(name), None) => {
                if !name.starts_with("refs/heads/") && !name.starts_with("refs/remotes/") {
                    return Err(
                        "target_ref must be a full local or remote-tracking branch ref".into(),
                    );
                }
                vepo_core::validate_ref_name(name)?;
            }
            (None, Some(oid)) => {
                if !matches!(oid.len(), 40 | 64)
                    || !oid.bytes().all(|b| matches!(b, b'0'..=b'9' | b'a'..=b'f'))
                {
                    return Err("target_oid must be a full lowercase Git commit ID".into());
                }
            }
            _ => return Err("expected exactly one of target_ref or target_oid".into()),
        }
        let valid = |argv: &[String]| {
            argv.first().is_some_and(|exe| Path::new(exe).is_absolute())
                && !argv.iter().any(|arg| arg.contains('\0'))
        };
        if let Some(plan) = compute {
            if !self.command.is_empty() || plan.steps.is_empty() {
                return Err("expected either command or a nonempty compute plan".into());
            }
            plan.validate_virtual().map_err(|e| e.to_string())?;
            if !plan.steps.iter().all(|s| valid(&s.command)) {
                return Err("compute integration requires absolute executables and no NULs".into());
            }
            if self.selected_compute.is_some() {
                for step in &plan.steps {
                    if matches!(step.inputs, InputSpec::Observed { .. })
                        || step.toolchain.installation_id.is_some()
                    {
                        return Err(
                            "selected_compute does not support Observed inputs or installation_id"
                                .into(),
                        );
                    }
                    if step
                        .toolchain
                        .binaries
                        .iter()
                        .any(|bin| !Path::new(bin).is_absolute() || bin.contains('\0'))
                    {
                        return Err(
                            "selected_compute requires absolute toolchain binaries without NULs"
                                .into(),
                        );
                    }
                }
            }
        } else if !valid(&self.command) {
            return Err("expected command argv with an absolute executable and no NULs".into());
        }
        if self
            .inputs
            .iter()
            .any(|p| !p.is_absolute() || p.as_os_str().as_encoded_bytes().contains(&0))
        {
            return Err("expected absolute integration input paths without NULs".into());
        }
        Ok(())
    }

    pub(super) fn worker_count(&self) -> usize {
        // Validation bounds the product at 32 before the session starts.
        let combinations = self.groups.iter().map(Vec::len).product::<usize>();
        self.selected_jobs.unwrap_or(1).min(combinations)
    }

    pub(super) fn selections(&self) -> Vec<Vec<String>> {
        let mut rows = vec![Vec::new()];
        for group in &self.groups {
            let mut next = Vec::new();
            for row in rows {
                for name in group {
                    let mut choice = row.clone();
                    choice.push(name.clone());
                    next.push(choice);
                }
            }
            rows = next;
        }
        rows
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;

    fn plan(groups: serde_json::Value) -> Plan {
        serde_json::from_value(json!({
            "groups": groups, "target_ref": "refs/heads/main", "command": ["/bin/true"]
        }))
        .unwrap()
    }

    #[test]
    fn bounded_plan_file() {
        let mut bytes =
            br#"{"groups":[["a"]],"target_ref":"refs/heads/main","command":["/bin/true"]}"#
                .to_vec();
        bytes.resize(MAX_BYTES, b' ');
        read_plan(&bytes[..]).unwrap();
        bytes.push(b' ');
        assert!(read_plan(&bytes[..]).is_err());
    }

    #[test]
    fn rejects_duplicate_and_unknown_fields() {
        for extra in [r#""command":["/bin/false"]"#, r#""unknown":true"#] {
            let input = format!(
                r#"{{"groups":[["a"]],"target_ref":"refs/heads/main","command":["/bin/true"],{extra}}}"#
            );
            assert!(read_plan(input.as_bytes()).is_err());
        }
    }

    #[test]
    fn virtual_plan_is_explicit_and_bounded() {
        let mut p = json!({
            "groups": [(0..32).map(|i| format!("n{i}")).collect::<Vec<_>>()],
            "target_ref":"refs/heads/main",
            "virtual_compute":{"steps":[{"name":"test","command":["/bin/true"]}]}
        });
        let parse = |v: &serde_json::Value| read_plan(v.to_string().as_bytes());
        let plan = parse(&p).unwrap();
        assert_eq!(plan.selections().len(), 32);
        // Existing clients may serialize the default command alongside a compute plan.
        let mut with_default = p.clone();
        with_default["command"] = json!([]);
        assert!(parse(&with_default).is_ok());
        assert!(plan.virtual_compute.unwrap().steps[0].cacheable);
        for typo in [
            json!({"cacheble":false}),
            json!({"cwd":"here"}),
            json!({"toolchain":{"binary":"foo"}}),
            json!({"inputs":{"Observed":{"ignore":["a"]}}}),
        ] {
            let mut bad = p.clone();
            bad["virtual_compute"]["steps"][0]
                .as_object_mut()
                .unwrap()
                .extend(typo.as_object().unwrap().clone());
            assert!(parse(&bad).is_err());
        }
        p["inputs"] = json!(["/tmp/external"]);
        assert!(!parse(&p).unwrap().virtual_compute.unwrap().steps[0].cacheable);
        p["groups"][0].as_array_mut().unwrap().push(json!("extra"));
        assert!(parse(&p).is_err());
        p["groups"] = json!([["author"]]);
        p["command"] = json!(["/bin/false"]);
        assert!(parse(&p).is_err());
        p["virtual_compute"] = json!(null);
        assert!(parse(&p).is_err());
        p.as_object_mut().unwrap().remove("command");
        p["virtual_compute"] = json!({"steps":[]});
        assert!(parse(&p).is_err());
        p["virtual_compute"] = json!({"steps":[{"name":"a","command":["local"]}]});
        assert!(parse(&p).is_err());
    }

    fn selected() -> serde_json::Value {
        json!({
            "groups":[["a"],["b"]], "target_ref":"refs/heads/main", "trusted_selected":true,
            "selected_compute":{"steps":[
                {"name":"build","command":["/bin/sh","-ec","true"],
                 "inputs":{"PathPrefixes":["src"]},"toolchain":{"binaries":["/usr/bin/env"]}},
                {"name":"test","command":["/bin/true"],"cacheable":false,
                 "deps":["build"],"toolchain":{"binaries":["/bin/true"]}}
            ]}
        })
    }

    #[test]
    fn selected_jobs_bound_parallelism_to_trusted_combinations() {
        let parse = |v: &serde_json::Value| read_plan(v.to_string().as_bytes());
        let mut p = selected();
        p["groups"] = json!([["a", "b"], ["c", "d"]]);
        assert_eq!(parse(&p).unwrap().worker_count(), 1);
        for jobs in 1..=4 {
            p["selected_jobs"] = json!(jobs);
            assert_eq!(parse(&p).unwrap().worker_count(), jobs);
        }
        p["groups"] = json!([["a", "b"], ["c"]]);
        assert_eq!(parse(&p).unwrap().worker_count(), 2);
        for bad in [
            json!(null),
            json!(0),
            json!(5),
            json!("2"),
            json!(1.5),
            json!(false),
        ] {
            p["selected_jobs"] = bad;
            assert!(parse(&p).is_err(), "{p}");
        }
        for mode in [
            json!({"command":["/bin/true"]}),
            json!({"virtual_compute":{"steps":[{"name":"test","command":["/bin/true"]}]}}),
        ] {
            let mut other = json!({"groups":[["a"]],"target_ref":"refs/heads/main"});
            other
                .as_object_mut()
                .unwrap()
                .extend(mode.as_object().unwrap().clone());
            assert_eq!(parse(&other).unwrap().worker_count(), 1);
            other["selected_jobs"] = json!(1);
            assert!(parse(&other).is_err(), "{other}");
        }
    }

    #[test]
    fn selected_binds_executables_once_and_respects_cache_policy() {
        let mut p = selected();
        let parse = |v: &serde_json::Value| {
            read_plan(v.to_string().as_bytes())
                .unwrap()
                .selected_compute
                .unwrap()
        };
        let steps = parse(&p).steps;
        assert_eq!(steps[0].toolchain.binaries, ["/usr/bin/env", "/bin/sh"]);
        assert_eq!(steps[1].toolchain.binaries, ["/bin/true"]);
        assert!(steps[0].cacheable);
        assert!(!steps[1].cacheable);
        p["inputs"] = json!(["/external"]);
        assert!(parse(&p).steps.iter().all(|s| !s.cacheable));
    }

    #[test]
    fn selected_requires_explicit_trust_and_one_supported_mode() {
        let reject =
            |v: serde_json::Value| assert!(read_plan(v.to_string().as_bytes()).is_err(), "{v}");
        let mut missing = selected();
        missing.as_object_mut().unwrap().remove("trusted_selected");
        reject(missing);
        for fields in [
            json!({"trusted_selected":false}),
            json!({"trusted_selected":"true"}),
            json!({"selected_compute":null}),
            json!({"selected_compute":{"steps":[]}}),
            json!({"command":["/bin/true"]}),
            json!({"isolate_budget":1}),
            json!({"virtual_compute":selected()["selected_compute"]}),
        ] {
            let mut p = selected();
            p.as_object_mut()
                .unwrap()
                .extend(fields.as_object().unwrap().clone());
            reject(p);
        }
        let mut private = selected();
        private.as_object_mut().unwrap().remove("selected_compute");
        private["command"] = json!(["/bin/true"]);
        reject(private);
        for fields in [
            json!({"command":["local"]}),
            json!({"command":["/bin/sh","a\0"]}),
            json!({"inputs":{"Observed":{}}}),
            json!({"toolchain":{"installation_id":"id"}}),
            json!({"toolchain":{"binaries":["env"]}}),
            json!({"outputs":["a","a/b"]}),
            json!({"cacheble":false}),
        ] {
            let mut p = selected();
            p["selected_compute"]["steps"][0]
                .as_object_mut()
                .unwrap()
                .extend(fields.as_object().unwrap().clone());
            reject(p);
        }
    }

    #[test]
    fn isolation_requires_a_bounded_budget_and_private_multi_group_plan() {
        let mut p = json!({
            "groups": [["a", "b"], ["c"]], "target_ref": "refs/heads/main",
            "command": ["/bin/true"]
        });
        let parse = |v: &serde_json::Value| read_plan(v.to_string().as_bytes());
        assert_eq!(parse(&p).unwrap().isolate_budget, None);
        for invalid in [
            json!(null),
            json!("1"),
            json!(true),
            json!(-1),
            json!(1.5),
            json!(0),
            json!(257),
        ] {
            p["isolate_budget"] = invalid;
            assert!(parse(&p).is_err(), "{p}");
        }
        p["isolate_budget"] = json!(1);
        assert_eq!(parse(&p).unwrap().isolate_budget, Some(1));
        p["groups"] = json!([["a", "b"]]);
        assert!(parse(&p).is_err());
        p["isolate_budget"] = json!(256);
        p["groups"] = json!((0..16).map(|i| [format!("g{i}")]).collect::<Vec<_>>());
        assert_eq!(parse(&p).unwrap().isolate_budget, Some(256));
        p["groups"].as_array_mut().unwrap().push(json!(["extra"]));
        assert!(parse(&p).is_err());
        p["groups"] = json!([["a"], ["b"]]);
        p.as_object_mut().unwrap().remove("command");
        p["virtual_compute"] = json!({"steps":[{"name":"test","command":["/bin/true"]}]});
        assert!(parse(&p).is_err());
    }

    #[test]
    fn compact_reports_requires_an_explicit_boolean() {
        let mut input = json!({
            "groups":[["a"]], "target_ref":"refs/heads/main", "command":["/bin/true"]
        });
        let parse = |v: &serde_json::Value| read_plan(v.to_string().as_bytes());
        assert!(!parse(&input).unwrap().compact_reports);
        for flag in [true, false] {
            input["compact_reports"] = json!(flag);
            assert_eq!(parse(&input).unwrap().compact_reports, flag);
        }
        for invalid in [json!(null), json!(1), json!("true")] {
            input["compact_reports"] = invalid;
            assert!(parse(&input).is_err());
        }
    }

    #[test]
    fn external_watch_requires_explicit_boolean() {
        let mut base = json!({
            "groups": [["a"]], "target_ref": "refs/heads/main", "command": ["/bin/true"]
        });
        let read = |value: &serde_json::Value| read_plan(&serde_json::to_vec(value).unwrap()[..]);
        assert!(!read(&base).unwrap().watch_refs);
        base["watch_refs"] = json!(true);
        assert!(read(&base).unwrap().watch_refs);
        for invalid in [json!("true"), json!(1), json!(null)] {
            base["watch_refs"] = invalid;
            assert!(read(&base).is_err());
        }
    }

    #[test]
    fn ordered_product() {
        let p = plan(json!([["b", "a"], ["tests"], ["x", "y", "z"]]));
        p.validate().unwrap();
        assert_eq!(
            p.selections(),
            [
                ["b", "tests", "x"],
                ["b", "tests", "y"],
                ["b", "tests", "z"],
                ["a", "tests", "x"],
                ["a", "tests", "y"],
                ["a", "tests", "z"]
            ]
        );
    }

    #[test]
    fn bounded_product() {
        let mut p = plan(json!([]));
        assert!(p.validate().is_err());
        p.groups = (0..32).map(|i| vec![format!("n{i}")]).collect();
        for (i, group) in p.groups.iter_mut().take(4).enumerate() {
            group.push(format!("alt{i}"));
        }
        p.validate().unwrap();
        assert_eq!(p.selections().len(), 16);
        p.groups.push(vec!["extra".into()]);
        assert!(p.validate().is_err());
        p.groups.pop();
        p.groups[4].push("extra".into());
        assert!(p.validate().is_err());
    }

    #[test]
    fn reject_invalid_inputs() {
        for groups in [
            json!([[]]),
            json!([[""]]),
            json!([["x", "x"]]),
            json!([["x"], ["x"]]),
            json!([["HEAD"]]),
            json!([["bad..name"]]),
            json!([["a".repeat(64)]]),
        ] {
            assert!(plan(groups).validate().is_err());
        }
    }

    #[test]
    fn requires_one_unambiguous_target() {
        let mut plan = json!({"groups":[["a"]], "command":["/bin/true"]});
        let valid = |v: &serde_json::Value| read_plan(v.to_string().as_bytes()).is_ok();
        assert!(!valid(&plan));
        for bad in [
            json!(null),
            json!("abcd123"),
            json!("A".repeat(40)),
            json!("z".repeat(40)),
            json!("1".repeat(41)),
        ] {
            plan["target_oid"] = bad;
            assert!(!valid(&plan));
        }
        for len in [40, 64] {
            plan["target_oid"] = json!("a".repeat(len));
            assert!(valid(&plan));
        }
        plan["target_ref"] = json!(null);
        assert!(!valid(&plan));
        plan["target_ref"] = json!("refs/heads/main");
        assert!(!valid(&plan));
        plan["target_oid"] = json!(null);
        assert!(!valid(&plan));
    }

    #[test]
    fn requires_explicit_ref_and_absolute_paths() {
        assert!(load(Path::new("plan.json")).is_err());
        let mut p = plan(json!([["x"]]));
        for target in [
            "main",
            "refs/tags/v1",
            "refs/heads/",
            "refs/heads/main^",
            "refs/heads/main~1",
            "refs/heads/main@{1}",
            "refs/heads/../main",
            "refs/remotes/",
            "refs/remotes//main",
            "refs/remotes/origin/*",
            "refs/remotes/origin/main.lock",
        ] {
            p.target_ref = Some(target.into());
            assert!(p.validate().is_err());
        }
        p.target_ref = Some("refs/remotes/origin/main".into());
        p.validate().unwrap();
        p.inputs.push("relative".into());
        assert!(p.validate().is_err());
        p.inputs.clear();
        for argv in [
            vec![],
            vec!["check".into()],
            vec!["/bin/check".into(), "\0".into()],
        ] {
            p.command = argv;
            assert!(p.validate().is_err());
        }
    }
}
