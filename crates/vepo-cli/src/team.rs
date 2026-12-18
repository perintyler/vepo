//! Foreground coordination on one trusted Linux account. No new transport
//! daemon, checkout, editor, or execution engine. Run clients via SSH.
use anyhow::{bail, ensure, Context, Result};
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use std::{
    cell::RefCell,
    collections::{BTreeMap, BTreeSet},
    fs::{self, File},
    io::{Read, Write},
    net::Shutdown,
    os::unix::{
        fs::PermissionsExt,
        net::{UnixListener, UnixStream},
    },
    path::{Path, PathBuf},
    time::Duration,
};
use vepo_core::{store::ReadPins, HashId, VepoStore};
use vepo_direct::VirtualView;
use vepo_project::live::{self, Check, Event, Snapshot};

#[derive(clap::Subcommand, Serialize, Deserialize)]
pub enum Action {
    /// Run the trusted plan in the foreground. Send SIGINT to retire workers.
    Watch {
        plan: PathBuf,
        #[arg(long, default_value_t = 2)]
        jobs: usize,
    },
    /// Submit the current head of an assigned ref, guarded by its full immutable ID.
    Submit { role: String, id: String },
    /// Read current selections and check feedback as JSON.
    Status,
    /// Recheck the current selection, invalidating previous approvals.
    Retry,
    /// Save the exact composition of a current passing attempt to a fresh local ref.
    Approve {
        key: String,
        attempt: String,
        #[arg(long = "as")]
        name: String,
    },
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Plan {
    base: String,
    artifact_dir: Option<String>,
    roles: BTreeMap<String, Vec<String>>,
    checks: Vec<Check>,
}

impl Plan {
    fn validate(&self) -> Result<()> {
        ensure!(
            matches!(self.base.len(), 40 | 64)
                && self
                    .base
                    .bytes()
                    .all(|c| c.is_ascii_hexdigit() && !c.is_ascii_uppercase()),
            "expected full Git base"
        );
        ensure!(
            !self.roles.is_empty() && self.roles.len() <= 64,
            "expected 1 to 64 roles"
        );
        let mut used = BTreeSet::new();
        let mut template = self.checks.clone();
        for check in &mut template {
            let mut paths = BTreeSet::new();
            for role in &mut check.inputs {
                let allowed = self.roles.get(role).context("unknown role")?;
                ensure!(
                    !allowed.is_empty()
                        && role.len() <= 64
                        && !role.is_empty()
                        && role
                            .bytes()
                            .all(|b| b.is_ascii_alphanumeric() || b"_-.".contains(&b)),
                    "invalid role or empty scope"
                );
                for path in allowed {
                    ensure!(
                        vepo_core::validate_rel_path(path)? == *path && paths.insert(path),
                        "invalid or overlapping paths in a check"
                    );
                }
                used.insert(role.clone());
                *role = blake3::hash(role.as_bytes()).to_string();
            }
        }
        ensure!(used.len() == self.roles.len(), "unused role");
        let template = Snapshot {
            generation: 1,
            checks: template,
        };
        if let Some(dir) = &self.artifact_dir {
            ensure!(
                vepo_core::validate_rel_path(dir)? == *dir,
                "invalid output directory"
            );
            live::validate_artifact(&template)
        } else {
            template.validate()
        }
    }

    fn ready(&self, selected: &BTreeMap<String, String>) -> Vec<Check> {
        let ready: Vec<_> = self
            .checks
            .iter()
            .filter_map(|c| {
                let inputs = c
                    .inputs
                    .iter()
                    .map(|role| selected.get(role).cloned())
                    .collect::<Option<Vec<_>>>()?;
                Some(Check {
                    inputs,
                    ..c.clone()
                })
            })
            .collect();
        if self.artifact_dir.is_some() && ready.len() < 2 {
            Vec::new()
        } else {
            ready
        }
    }
}

struct Session<'a> {
    root: &'a Path,
    store: &'a VepoStore,
    plan: Plan,
    selected: BTreeMap<String, String>,
    inputs: BTreeMap<String, ReadPins<'a>>,
    results: BTreeMap<String, ReadPins<'a>>,
    feedback: BTreeMap<String, Value>,
    generation: u64,
}

impl Session<'_> {
    fn submit(&mut self, role: &str, id: &str) -> Result<()> {
        let allowed = self.plan.roles.get(role).context("unknown team role")?;
        ensure!(
            self.store
                .get_ref_id(role)?
                .is_some_and(|x| x.as_str() == id),
            "submit requires the exact current role head"
        );
        let (sources, pins) = self.store.retain_inputs(&[id])?;
        let delta = &sources[0];
        ensure!(
            delta.id.as_str() == id
                && delta.base.git_oid == self.plan.base
                && delta.conflicts.is_empty(),
            "wrong base, ambiguous ID or conflict"
        );
        let paths = VirtualView::for_delta(self.root, delta, self.store.cas()).touched_paths();
        ensure!(
            !paths.is_empty() && paths.iter().all(|p| allowed.contains(p)),
            "empty or out-of-scope proposal"
        );
        if self.generation > 0
            && self.plan.artifact_dir.is_some()
            && self.plan.checks[0].inputs.iter().any(|n| n == role)
        {
            ensure!(
                self.selected.get(role).is_some_and(|v| v == id),
                "session build is fixed, restart the watcher to change its inputs"
            );
        }
        self.inputs.insert(role.into(), pins);
        self.selected.insert(role.into(), id.into());
        Ok(())
    }

    fn request(&mut self, action: Action) -> Result<(Value, Option<Snapshot>)> {
        let retry = matches!(action, Action::Retry);
        let previous = self.plan.ready(&self.selected);
        match action {
            Action::Watch { .. } => bail!("already watching"),
            Action::Status => {}
            Action::Retry => {
                ensure!(!previous.is_empty(), "nothing ready");
                for c in previous
                    .iter()
                    .skip(usize::from(self.plan.artifact_dir.is_some()))
                {
                    ensure!(
                        self.feedback
                            .get(&c.key)
                            .is_some_and(|r| r["event"] == "finished" || r["event"] == "failed"),
                        "wait for current checks to retire"
                    );
                }
            }
            Action::Submit { role, id } => self.submit(&role, &id)?,
            Action::Approve { key, attempt, name } => {
                ensure!(!self.plan.roles.contains_key(&name), "reserved role name");
                let result = self.feedback.get(&key).context("no current result")?;
                ensure!(
                    result["event"] == "finished"
                        && result["attempt"] == attempt
                        && self.results.contains_key(&key),
                    "expected current passing attempt"
                );
                let id = result["integrated"]
                    .as_str()
                    .context("missing integration")?;
                self.store.create_ref(&name, &HashId(id.into()))?;
                return Ok((json!({"saved":name,"id":id,"check":result}), None));
            }
        }
        let checks = self.plan.ready(&self.selected);
        let next = if retry || checks != previous {
            self.generation += 1;
            self.feedback.clear();
            self.results.clear();
            Some(Snapshot {
                generation: self.generation,
                checks: checks.clone(),
            })
        } else {
            None
        };
        let keys: Vec<_> = checks.iter().map(|c| &c.key).collect();
        Ok((
            json!({"generation":self.generation,"selected":self.selected,"ready":keys,"checks":self.feedback}),
            next,
        ))
    }

    fn observe(&mut self, event: &Event) -> Result<()> {
        let mut row = serde_json::to_value(event)?;
        if row["generation"] != self.generation || row["stale"] == true {
            return Ok(());
        }
        let Some(key) = row["key"].as_str().map(str::to_owned) else {
            return Ok(());
        };
        if row["event"] == "superseded" {
            return Ok(());
        }
        if row["event"] == "started" || row["event"] == "finished" {
            let id = row["integrated"]
                .as_str()
                .context("missing integrated ID")?;
            let (ds, pins) = self.store.retain_inputs(&[id])?;
            ensure!(ds[0].id.as_str() == id, "ambiguous integrated ID");
            self.results.insert(key.clone(), pins);
        }
        if let Some(d) = row.as_object_mut().unwrap().remove("diagnostic") {
            row["attempt"] = d["receipt"]["attempt"].clone();
            row["artifact"] = d["receipt"]["artifact"].clone();
            row["exit_code"] = d["exec"]["exit_code"].clone();
            for stream in ["stdout", "stderr"] {
                if let Some(s) = d["exec"][stream].as_str() {
                    let start = s.char_indices().rev().nth(2047).map_or(0, |(i, _)| i);
                    row[stream] = json!(&s[start..]);
                }
            }
        }
        self.feedback.insert(key, row);
        Ok(())
    }
}

fn send(socket: &Path, action: Action) -> Result<()> {
    let mut client =
        UnixStream::connect(socket).context("start vepo team watch on the same repository")?;
    client.set_read_timeout(Some(Duration::from_secs(30)))?;
    client.write_all(&serde_json::to_vec(&action)?)?;
    client.shutdown(Shutdown::Write)?;
    let response: Value = serde_json::from_reader(client)?;
    if let Some(err) = response["error"].as_str() {
        bail!("{err}")
    }
    println!("{}", response["ok"]);
    Ok(())
}

fn serve(listener: &UnixListener, state: &mut Session<'_>) -> Result<Option<Snapshot>> {
    let (mut stream, _) = match listener.accept() {
        Ok(client) => client,
        Err(e)
            if matches!(
                e.kind(),
                std::io::ErrorKind::WouldBlock | std::io::ErrorKind::Interrupted
            ) =>
        {
            return Ok(None)
        }
        Err(e) => return Err(e.into()),
    };
    stream.set_read_timeout(Some(Duration::from_millis(500)))?;
    stream.set_write_timeout(Some(Duration::from_millis(500)))?;
    let request = || -> Result<Action> {
        let mut bytes = Vec::new();
        (&stream).take(4097).read_to_end(&mut bytes)?;
        ensure!(bytes.len() <= 4096, "team request too large");
        Ok(serde_json::from_slice(&bytes)?)
    };
    let (response, next) = match request().and_then(|a| state.request(a)) {
        Ok((value, next)) => (json!({"ok":value}), next),
        Err(e) => (json!({"error":format!("{e:#}")}), None),
    };
    // Disconnected submitters can query status. Never discard an accepted selection.
    let _ = stream.write_all(&serde_json::to_vec(&response)?);
    Ok(next)
}

pub fn run(root: &Path, action: Action) -> Result<()> {
    ensure!(
        cfg!(target_os = "linux"),
        "team requires Linux virtual execution"
    );
    let store = VepoStore::open(root)?;
    let socket = store.vepo_dir().join("team.sock");
    let Action::Watch { plan, jobs } = action else {
        return send(&socket, action);
    };
    let mut data = Vec::new();
    File::open(plan)?.take(65537).read_to_end(&mut data)?;
    ensure!(data.len() <= 65536, "team plan too large");
    let plan: Plan = serde_json::from_slice(&data)?;
    plan.validate()?;
    live::validate_jobs(jobs)?;
    let lock = File::options()
        .create(true)
        .truncate(false)
        .write(true)
        .open(store.vepo_dir().join("team.lock"))?;
    lock.try_lock()
        .context("another team controller owns this store")?;
    if let Ok(meta) = socket.symlink_metadata() {
        use std::os::unix::fs::FileTypeExt;
        ensure!(
            meta.file_type().is_socket(),
            "refusing to replace non-socket"
        );
        fs::remove_file(&socket)?;
    }
    let listener = UnixListener::bind(&socket)?;
    fs::set_permissions(&socket, fs::Permissions::from_mode(0o600))?;
    listener.set_nonblocking(true)?;
    let dir = plan.artifact_dir.clone();
    let state = RefCell::new(Session {
        root,
        store: &store,
        plan,
        selected: BTreeMap::new(),
        inputs: BTreeMap::new(),
        results: BTreeMap::new(),
        feedback: BTreeMap::new(),
        generation: 0,
    });
    let mut emit = super::live::event_writer()?;
    let result = live::follow(
        root,
        &store,
        jobs,
        super::live::cancellation()?,
        dir.as_deref(),
        || serve(&listener, &mut state.borrow_mut()),
        |event| {
            state.borrow_mut().observe(event)?;
            emit(event)
        },
    );
    fs::remove_file(socket)?;
    ensure!(result?, "team producer failed");
    Ok(())
}
