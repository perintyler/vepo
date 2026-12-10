use anyhow::{bail, Context, Result};
use clap::{Parser, Subcommand, ValueEnum};
use std::collections::BTreeMap;
use std::fs;
use std::io::Read;
use std::path::{Path, PathBuf};
use vepo_core::{BaseRef, Provenance, VepoStore};
use vepo_direct::VirtualView;
use vepo_git::{current_head, export_to_branch};
use vepo_project::{
    run_in_virtual_checkout, LinuxOverlayProjector, MacMicroVMProjector, MacWarmSkeletonProjector,
    MountOpts, Projector,
};

#[derive(Parser)]
#[command(
    name = "vepo",
    version,
    about = "Composable Semantic Deltas + Ephemeral Virtual Checkouts for Coding Agents"
)]
struct Cli {
    /// Repository root directory (defaults to current working directory)
    #[arg(short = 'C', long, global = true)]
    repo: Option<PathBuf>,

    #[command(subcommand)]
    cmd: Cmd,
}

#[derive(Copy, Clone, ValueEnum)]
enum BackendChoice {
    Auto,
    MacSkeleton,
    LinuxOverlay,
    MacVm,
}

#[derive(Subcommand)]
enum Cmd {
    /// Initialize `.vepo/` store in the repository
    Init,
    /// Create a new named Delta anchored at current Git HEAD
    New {
        name: String,
        #[arg(short, long, default_value = "user")]
        author: String,
    },
    /// O(1) fork an existing Delta ref/ID into a new named ref
    Fork { from: String, to: String },
    /// List all named Deltas
    List,
    /// Show Delta DAG history
    Log {
        target: String,
        #[arg(short, long, default_value_t = 20)]
        limit: usize,
    },
    /// O(1) rewind a named Delta ref N steps back
    Rewind {
        target: String,
        #[arg(short, long, default_value_t = 1)]
        steps: usize,
    },
    /// Drop a single semantic operation by (path, key) from a Delta
    Unrecord {
        target: String,
        path: String,
        key: String,
    },
    /// Zero-checkout read of a file in Base ⊕ Delta
    Read { target: String, path: String },
    /// Zero-checkout parallel regex grep across Base ⊕ Delta
    Grep {
        target: String,
        pattern: String,
        #[arg(short, long, default_value_t = 100)]
        max: usize,
    },
    /// Zero-checkout Tree-sitter symbol outline of a file in Base ⊕ Delta
    Symbols { target: String, path: String },
    /// Zero-checkout file edit (auto-lifted into Tier-1 commutative ops)
    Edit {
        target: String,
        path: String,
        #[arg(long)]
        file: Option<PathBuf>,
        #[arg(long)]
        stdin: bool,
        #[arg(short, long, default_value = "direct edit")]
        message: String,
    },
    /// Zero-checkout file delete (marks file deleted in Delta without touching host disk)
    Rm {
        target: String,
        path: String,
        #[arg(short, long, default_value = "delete file")]
        message: String,
    },
    /// Inspect lifted operations and unified diff for a Delta
    Diff {
        target: String,
        #[arg(long)]
        ops_only: bool,
    },
    /// Algebraically compose N Deltas into a new Delta (with first-class Conflicts)
    Compose {
        #[arg(required = true)]
        deltas: Vec<String>,
        #[arg(long = "as")]
        as_ref: Option<String>,
    },
    /// Inspect first-class conflicts on a Delta
    Conflicts { target: String },
    /// Resolve a first-class conflict on a Delta by choosing side index (0, 1, ...) or --drop
    Resolve {
        target: String,
        conflict_id: String,
        #[arg(long)]
        side: Option<usize>,
        #[arg(long)]
        drop: bool,
    },
    /// Execute a command inside an isolated ephemeral Virtual Checkout with Split-Plane Write-Back
    Run {
        target: String,
        #[arg(long, value_enum, default_value_t = BackendChoice::Auto)]
        backend: BackendChoice,
        #[arg(long)]
        vm: Option<String>,
        #[arg(long)]
        sudo: bool,
        #[arg(long)]
        net_isolate: bool,
        #[arg(long)]
        readonly: Vec<String>,
        #[arg(long)]
        env_file: Option<PathBuf>,
        #[arg(long)]
        on_mount: Option<String>,
        #[arg(long)]
        on_teardown: Option<String>,
        #[arg(long)]
        no_capture: bool,
        #[arg(long)]
        writable_deps: bool,
        #[arg(last = true, required = true)]
        command: Vec<String>,
    },
    /// Run a long-lived dev server in a Virtual Checkout, live-syncing any `vepo edit`/`rewind`/`compose` changes into it
    Serve {
        target: String,
        #[arg(long)]
        port: Option<u16>,
        #[arg(long, default_value_t = 100)]
        poll_ms: u64,
        #[arg(last = true, required = true)]
        command: Vec<String>,
    },
    /// Re-anchor a Delta onto a newer Git commit (e.g. HEAD after `main` advances)
    Rebase {
        target: String,
        #[arg(long, default_value = "HEAD")]
        onto: String,
    },
    /// Speculative Multi-Agent Verifier: compose Δ1 ⊕ Δ2 ... and run a test command in a Virtual Checkout
    Verify {
        #[arg(required = true)]
        deltas: Vec<String>,
        #[arg(long, value_enum, default_value_t = BackendChoice::Auto)]
        backend: BackendChoice,
        #[arg(long)]
        vm: Option<String>,
        #[arg(last = true, required = true)]
        command: Vec<String>,
    },
    /// Export a Delta to a real Git branch without touching the working tree
    Export {
        target: String,
        #[arg(short, long)]
        branch: String,
        #[arg(short, long, default_value = "Export from vepo")]
        message: String,
        #[arg(long)]
        force: bool,
    },
    /// Start the `vepo` MCP server over stdio
    Mcp,
}

fn select_projector(
    repo_root: &Path,
    base_oid: &str,
    choice: BackendChoice,
    vm_name: Option<&str>,
    sudo: bool,
    net_isolate: bool,
) -> Result<Box<dyn Projector>> {
    match choice {
        BackendChoice::LinuxOverlay => Ok(Box::new(LinuxOverlayProjector::new(
            repo_root,
            sudo,
            net_isolate,
        ))),
        BackendChoice::MacSkeleton => {
            Ok(Box::new(MacWarmSkeletonProjector::new(repo_root, base_oid)))
        }
        BackendChoice::MacVm => {
            let vm = vm_name
                .map(str::to_string)
                .or_else(MacMicroVMProjector::detect_running_lima_vm)
                .context("no running Lima VM found; pass --vm <name>")?;
            Ok(Box::new(MacMicroVMProjector::new(repo_root, vm)))
        }
        BackendChoice::Auto => {
            if cfg!(target_os = "linux") {
                Ok(Box::new(LinuxOverlayProjector::new(
                    repo_root,
                    sudo,
                    net_isolate,
                )))
            } else {
                Ok(Box::new(MacWarmSkeletonProjector::new(repo_root, base_oid)))
            }
        }
    }
}

fn main() -> Result<()> {
    let cli = Cli::parse();
    let repo_root = match cli.repo {
        Some(p) => fs::canonicalize(&p).unwrap_or(p),
        None => std::env::current_dir()?,
    };

    match cli.cmd {
        Cmd::Init => {
            VepoStore::init(&repo_root)?;
            println!("Initialized vepo store at {}/.vepo", repo_root.display());
        }
        Cmd::New { name, author } => {
            let store = VepoStore::open(&repo_root)?;
            let head = current_head(&repo_root)?;
            let d = store.create_delta(
                Some(&name),
                vec![],
                BaseRef {
                    repo_root: repo_root.display().to_string(),
                    git_oid: head.clone(),
                },
                vec![],
                Provenance::new(author, format!("new delta {name}")),
            )?;
            println!(
                "Created delta `{name}` ({}) anchored at {}",
                d.id.short(),
                &head[..head.len().min(12)]
            );
        }
        Cmd::Fork { from, to } => {
            let store = VepoStore::open(&repo_root)?;
            let d = store.fork(&from, &to)?;
            println!("Forked `{from}` -> `{to}` ({})", d.id.short());
        }
        Cmd::List => {
            let store = VepoStore::open(&repo_root)?;
            let refs = store.list_refs()?;
            if refs.is_empty() {
                println!("(no deltas)");
            } else {
                for (name, id) in refs {
                    let d = store.get_delta(&id)?;
                    let c_str = if d.has_conflicts() {
                        format!(" [{} CONFLICTS]", d.conflicts.len())
                    } else {
                        String::new()
                    };
                    println!(
                        "{:<20} {}  ({} ops){}",
                        name,
                        id.short(),
                        d.ops.len(),
                        c_str
                    );
                }
            }
        }
        Cmd::Log { target, limit } => {
            let store = VepoStore::open(&repo_root)?;
            for d in store.history(&target, limit)? {
                println!(
                    "{}  {}  [{}]  ({} ops, {} conflicts)  {}",
                    d.id.short(),
                    d.provenance.created_at.format("%Y-%m-%d %H:%M:%S"),
                    d.provenance.author,
                    d.ops.len(),
                    d.conflicts.len(),
                    d.provenance.message
                );
            }
        }
        Cmd::Rewind { target, steps } => {
            let store = VepoStore::open(&repo_root)?;
            let d = store.rewind(&target, steps)?;
            println!("Rewound `{target}` to {}", d.id.short());
        }
        Cmd::Unrecord { target, path, key } => {
            let store = VepoStore::open(&repo_root)?;
            let d = store.unrecord_op(&target, &path, &key, Some(&target))?;
            println!(
                "Unrecorded `{path}::{key}` -> `{target}` is now {} ({} ops)",
                d.id.short(),
                d.ops.len()
            );
        }
        Cmd::Read { target, path } => {
            let store = VepoStore::open(&repo_root)?;
            let d = store.resolve(&target)?;
            let view = VirtualView::for_delta(&repo_root, &d, store.cas());
            match view.read_file(&path)? {
                Some((bytes, _)) => print!("{}", String::from_utf8_lossy(&bytes)),
                None => bail!("file not found in delta `{target}`: {path}"),
            }
        }
        Cmd::Grep {
            target,
            pattern,
            max,
        } => {
            let store = VepoStore::open(&repo_root)?;
            let d = store.resolve(&target)?;
            let view = VirtualView::for_delta(&repo_root, &d, store.cas());
            for m in view.grep(&pattern, max)? {
                let tag = if m.from_delta { "[Δ]" } else { "   " };
                println!("{tag} {}:{}: {}", m.path, m.line_number, m.line);
            }
        }
        Cmd::Symbols { target, path } => {
            let store = VepoStore::open(&repo_root)?;
            let d = store.resolve(&target)?;
            let view = VirtualView::for_delta(&repo_root, &d, store.cas());
            for s in view.symbols(&path)? {
                let doc = if s.has_doc { " (doc)" } else { "" };
                println!(
                    "{:<32} bytes {}..{}{}",
                    s.symbol, s.start_byte, s.end_byte, doc
                );
            }
        }
        Cmd::Edit {
            target,
            path,
            file,
            stdin,
            message,
        } => {
            let store = VepoStore::open(&repo_root)?;
            let d = store.resolve(&target)?;
            let content = if let Some(src) = file {
                fs::read(src)?
            } else if stdin {
                let mut buf = Vec::new();
                std::io::stdin().read_to_end(&mut buf)?;
                buf
            } else {
                bail!("pass --file <path> or --stdin");
            };
            let next = VirtualView::edit_file(
                &store,
                &repo_root,
                &d,
                Some(&target),
                &path,
                Some(&content),
                None,
                "cli",
                &message,
            )?;
            println!(
                "Updated `{target}` -> {} ({} total ops)",
                next.id.short(),
                next.ops.len()
            );
        }
        Cmd::Rm {
            target,
            path,
            message,
        } => {
            let store = VepoStore::open(&repo_root)?;
            let d = store.resolve(&target)?;
            let next = VirtualView::edit_file(
                &store,
                &repo_root,
                &d,
                Some(&target),
                &path,
                None,
                None,
                "cli",
                &message,
            )?;
            println!(
                "Marked `{path}` deleted in `{target}` -> {} ({} total ops)",
                next.id.short(),
                next.ops.len()
            );
        }
        Cmd::Diff { target, ops_only } => {
            let store = VepoStore::open(&repo_root)?;
            let d = store.resolve(&target)?;
            println!(
                "Delta {} ({} ops, {} conflicts):",
                d.id.short(),
                d.ops.len(),
                d.conflicts.len()
            );
            for op in &d.ops {
                println!("  [T{}] {} :: {}", op.tier as u8, op.path, op.key);
            }
            if !ops_only {
                let view = VirtualView::for_delta(&repo_root, &d, store.cas());
                for path in view.touched_paths() {
                    let base_str =
                        vepo_direct::read_base_file(&repo_root, Some(&d.base.git_oid), &path)?
                            .map(|(b, _)| String::from_utf8_lossy(&b).to_string())
                            .unwrap_or_default();
                    let new_str = view
                        .read_file(&path)?
                        .map(|(b, _)| String::from_utf8_lossy(&b).to_string())
                        .unwrap_or_default();
                    let diff = similar::TextDiff::from_lines(&base_str, &new_str);
                    println!("\n--- a/{path}\n+++ b/{path}");
                    print!("{}", diff.unified_diff().context_radius(3));
                }
            }
        }
        Cmd::Compose { deltas, as_ref } => {
            let store = VepoStore::open(&repo_root)?;
            let refs: Vec<&str> = deltas.iter().map(String::as_str).collect();
            let composed = store.compose(&refs, as_ref.as_deref(), "cli")?;
            println!(
                "Composed -> {} ({} ops, {} conflicts)",
                composed.id.short(),
                composed.ops.len(),
                composed.conflicts.len()
            );
            for c in &composed.conflicts {
                println!(
                    "  CONFLICT [{}] {} :: {} — {}",
                    c.id.short(),
                    c.path,
                    c.key,
                    c.reason
                );
            }
        }
        Cmd::Conflicts { target } => {
            let store = VepoStore::open(&repo_root)?;
            let d = store.resolve(&target)?;
            if d.conflicts.is_empty() {
                println!("No conflicts on `{target}`.");
            } else {
                println!("{}", serde_json::to_string_pretty(&d.conflicts)?);
            }
        }
        Cmd::Resolve {
            target,
            conflict_id,
            side,
            drop,
        } => {
            let store = VepoStore::open(&repo_root)?;
            let d = store.resolve(&target)?;
            let conflict = d
                .conflicts
                .iter()
                .find(|c| c.id.as_str() == conflict_id || c.id.short() == conflict_id)
                .context("conflict ID not found on delta")?;
            let chosen_op = if drop {
                None
            } else if let Some(idx) = side {
                let s = conflict
                    .sides
                    .get(idx)
                    .with_context(|| format!("side index {idx} out of range"))?;
                Some(s.op.clone())
            } else {
                bail!("pass --side <index> or --drop");
            };
            let resolved = vepo_core::resolve_conflict(
                &d,
                &conflict_id,
                chosen_op,
                Provenance::new("cli", format!("resolve conflict {conflict_id}")),
            )
            .context("failed to resolve conflict")?;
            store.put_delta(&resolved)?;
            store.set_ref(&target, &resolved.id)?;
            println!(
                "Resolved conflict `{conflict_id}` -> `{target}` is now {} ({} remaining conflicts)",
                resolved.id.short(),
                resolved.conflicts.len()
            );
        }
        Cmd::Run {
            target,
            backend,
            vm,
            sudo,
            net_isolate,
            readonly,
            env_file,
            on_mount,
            on_teardown,
            no_capture,
            writable_deps,
            command,
        } => {
            let store = VepoStore::open(&repo_root)?;
            let d = store.resolve(&target)?;
            let virtual_env_file = match env_file {
                Some(p) => Some(fs::read_to_string(p)?),
                None => None,
            };
            let opts = MountOpts {
                virtual_env_file,
                readonly_paths: readonly,
                on_mount_hook: on_mount,
                on_teardown_hook: on_teardown,
                capture_writes: !no_capture,
                artifact_overlay_dir: None,
                writable_deps,
                delta_name: Some(target.clone()),
            };
            let projector = select_projector(
                &repo_root,
                &d.base.git_oid,
                backend,
                vm.as_deref(),
                sudo,
                net_isolate,
            )?;
            let outcome = run_in_virtual_checkout(
                projector.as_ref(),
                &store,
                &repo_root,
                &d,
                Some(&target),
                &command[0],
                &command[1..],
                &BTreeMap::new(),
                &opts,
                !no_capture,
            )?;
            print!("{}", outcome.exec.stdout);
            eprint!("{}", outcome.exec.stderr);
            eprintln!(
                "[vepo] mount={}ms exec={}ms exit={} lifted={} artifacts_ignored={}",
                outcome.mount_ms,
                outcome.exec.duration_ms,
                outcome.exec.exit_code,
                outcome.source_files_lifted.len(),
                outcome.artifact_files_ignored.len(),
            );
            if outcome.exec.exit_code != 0 {
                std::process::exit(outcome.exec.exit_code);
            }
        }
        Cmd::Serve {
            target,
            port,
            poll_ms,
            command,
        } => {
            let store = VepoStore::open(&repo_root)?;
            let mut cur = store.resolve(&target)?;
            let projector = MacWarmSkeletonProjector::new(&repo_root, &cur.base.git_oid);
            let view = VirtualView::for_delta(&repo_root, &cur, store.cas());
            let mut opts = MountOpts {
                capture_writes: true,
                delta_name: Some(target.clone()),
                ..Default::default()
            };
            opts.artifact_overlay_dir = vepo_project::find_artifact_cache_dir(&store, &cur);
            let checkout = projector.mount(&view, &opts)?;
            let mut cur_paths: std::collections::BTreeSet<String> =
                view.touched_paths().into_iter().collect();

            let eff_port = port.unwrap_or(3000 + checkout.slot_index as u16);
            eprintln!(
                "[vepo serve] mounted `{target}` ({}) at {} (slot={}, port={})",
                cur.id.short(),
                checkout.mount_path.display(),
                checkout.slot_index,
                eff_port
            );

            let mut child_cmd = {
                #[cfg(target_os = "macos")]
                {
                    let profile = format!(
                        "(version 1)\n(allow default)\n(deny file-write* (subpath \"{}\"))\n(allow file-write* (subpath \"{}\"))\n",
                        repo_root.display(),
                        checkout.mount_path.display()
                    );
                    let mut c = std::process::Command::new("sandbox-exec");
                    c.arg("-p")
                        .arg(profile)
                        .arg(&command[0])
                        .args(&command[1..]);
                    c
                }
                #[cfg(not(target_os = "macos"))]
                {
                    let mut c = std::process::Command::new(&command[0]);
                    c.args(&command[1..]);
                    c
                }
            };
            child_cmd
                .current_dir(&checkout.mount_path)
                .env("PORT", eff_port.to_string())
                .env("VEPO_DELTA", &target)
                .env("VEPO_SLOT", checkout.slot_index.to_string())
                .env("VEPO_PORT_OFFSET", (checkout.slot_index * 100).to_string());

            let mut child = child_cmd.spawn()?;
            let poll_dur = std::time::Duration::from_millis(poll_ms);

            let exit_code = loop {
                if let Some(status) = child.try_wait()? {
                    break status.code().unwrap_or(0);
                }
                std::thread::sleep(poll_dur);

                if let Ok(latest) = store.resolve(&target) {
                    if latest.id != cur.id {
                        let t_sync = std::time::Instant::now();
                        let latest_view = VirtualView::for_delta(&repo_root, &latest, store.cas());
                        let new_paths: std::collections::BTreeSet<String> =
                            latest_view.touched_paths().into_iter().collect();

                        // Revert paths that were removed (e.g. via rewind/unrecord)
                        for old_p in cur_paths.difference(&new_paths) {
                            if let Ok(clean) = vepo_core::validate_rel_path(old_p) {
                                let dst = checkout.mount_path.join(&clean);
                                let _ = fs::remove_file(&dst);
                                if let Ok(Some((base_b, _))) = vepo_direct::read_base_file(
                                    &repo_root,
                                    Some(&latest.base.git_oid),
                                    &clean,
                                ) {
                                    if let Some(parent) = dst.parent() {
                                        let _ = fs::create_dir_all(parent);
                                    }
                                    let _ = fs::write(&dst, &base_b);
                                }
                            }
                        }

                        // Sync updated/new paths from latest Delta
                        for rel in &new_paths {
                            if let Ok(clean) = vepo_core::validate_rel_path(rel) {
                                let dst = checkout.mount_path.join(&clean);
                                if let Ok(Some((bytes, _))) = latest_view.read_file(&clean) {
                                    if let Some(parent) = dst.parent() {
                                        let _ = fs::create_dir_all(parent);
                                    }
                                    let _ = fs::write(&dst, &bytes);
                                } else {
                                    let _ = fs::remove_file(&dst);
                                }
                            }
                        }

                        eprintln!(
                            "[vepo serve] live-synced `{target}` -> {} ({} files) in {}ms",
                            latest.id.short(),
                            new_paths.len(),
                            t_sync.elapsed().as_millis()
                        );
                        cur = latest;
                        cur_paths = new_paths;
                    }
                }
            };

            projector.unmount(checkout)?;
            if exit_code != 0 {
                std::process::exit(exit_code);
            }
        }
        Cmd::Rebase { target, onto } => {
            let store = VepoStore::open(&repo_root)?;
            let d = store.resolve(&target)?;
            let out = std::process::Command::new("git")
                .arg("-C")
                .arg(&repo_root)
                .args(["rev-parse", "--verify", &onto])
                .output()?;
            if !out.status.success() {
                bail!(
                    "failed to resolve `{onto}`: {}",
                    String::from_utf8_lossy(&out.stderr).trim()
                );
            }
            let new_oid = String::from_utf8_lossy(&out.stdout).trim().to_string();
            if d.base.git_oid == new_oid {
                println!(
                    "`{target}` is already anchored at {}",
                    &new_oid[..new_oid.len().min(12)]
                );
                return Ok(());
            }

            let mut by_path: BTreeMap<String, Vec<vepo_core::DeltaOp>> = BTreeMap::new();
            for op in &d.ops {
                by_path.entry(op.path.clone()).or_default().push(op.clone());
            }

            let mut rebased_ops = Vec::new();
            let mut conflicts = Vec::new();

            for (path, ops) in by_path {
                let new_base = vepo_direct::read_base_file(&repo_root, Some(&new_oid), &path)?;
                let (nb_bytes, nb_exec) = match new_base {
                    Some((b, e)) => (Some(b), e),
                    None => (None, false),
                };

                match vepo_lift::project_file(
                    &path,
                    nb_bytes.as_deref(),
                    nb_exec,
                    &ops,
                    store.cas(),
                ) {
                    Ok(Some((projected, exec))) => {
                        let relifted = vepo_lift::lift_file(
                            &path,
                            nb_bytes.as_deref(),
                            Some(&projected),
                            exec,
                            store.cas(),
                        )?;
                        rebased_ops.extend(relifted);
                    }
                    Ok(None) => {
                        rebased_ops.push(vepo_core::DeltaOp {
                            path,
                            tier: vepo_core::OpTier::Blob,
                            key: "file:*".to_string(),
                            op: vepo_core::OpKind::DeleteFile,
                        });
                    }
                    Err(_) => {
                        let sides = ops
                            .into_iter()
                            .map(|op| vepo_core::ConflictSide {
                                delta_id: d.id.clone(),
                                op,
                            })
                            .collect();
                        conflicts.push(vepo_core::Conflict::new(
                            path,
                            "rebase:*",
                            format!(
                                "Upstream commit {} modified the same symbol/hunk as delta `{target}`",
                                &new_oid[..new_oid.len().min(12)]
                            ),
                            sides,
                        ));
                    }
                }
            }

            let new_delta = vepo_core::Delta::new(
                vec![d.id.clone()],
                BaseRef {
                    repo_root: d.base.repo_root.clone(),
                    git_oid: new_oid.clone(),
                },
                rebased_ops,
                conflicts,
                Provenance::new("vepo-rebase", format!("rebase onto {onto}")),
            );
            store.put_delta(&new_delta)?;
            store.cas_ref(&target, &d.id, &new_delta.id)?;
            println!(
                "Rebased `{target}` onto {} -> {} ({} ops, {} conflicts)",
                &new_oid[..new_oid.len().min(12)],
                new_delta.id.short(),
                new_delta.ops.len(),
                new_delta.conflicts.len()
            );
            for c in &new_delta.conflicts {
                println!(
                    "  CONFLICT [{}] {} :: {} — {}",
                    c.id.short(),
                    c.path,
                    c.key,
                    c.reason
                );
            }
        }
        Cmd::Verify {
            deltas,
            backend,
            vm,
            command,
        } => {
            let store = VepoStore::open(&repo_root)?;
            let refs: Vec<&str> = deltas.iter().map(String::as_str).collect();
            let composed = store.compose(&refs, None, "vepo-verify")?;
            if composed.has_conflicts() {
                eprintln!(
                    "[vepo verify] {} structural conflict(s) detected before execution:",
                    composed.conflicts.len()
                );
                for c in &composed.conflicts {
                    eprintln!(
                        "  CONFLICT [{}] {} :: {} — {}",
                        c.id.short(),
                        c.path,
                        c.key,
                        c.reason
                    );
                }
                std::process::exit(2);
            }
            let projector = select_projector(
                &repo_root,
                &composed.base.git_oid,
                backend,
                vm.as_deref(),
                false,
                false,
            )?;
            let outcome = run_in_virtual_checkout(
                projector.as_ref(),
                &store,
                &repo_root,
                &composed,
                None,
                &command[0],
                &command[1..],
                &BTreeMap::new(),
                &MountOpts::default(),
                false,
            )?;
            print!("{}", outcome.exec.stdout);
            eprint!("{}", outcome.exec.stderr);
            eprintln!(
                "[vepo verify] composed={} ({} ops) mount={}ms exec={}ms exit={}",
                composed.id.short(),
                composed.ops.len(),
                outcome.mount_ms,
                outcome.exec.duration_ms,
                outcome.exec.exit_code
            );
            if outcome.exec.exit_code != 0 {
                std::process::exit(outcome.exec.exit_code);
            }
        }
        Cmd::Export {
            target,
            branch,
            message,
            force,
        } => {
            let store = VepoStore::open(&repo_root)?;
            let d = store.resolve(&target)?;
            if d.has_conflicts() {
                bail!(
                    "cannot export delta `{target}` with {} unresolved conflict(s)",
                    d.conflicts.len()
                );
            }
            let view = VirtualView::for_delta(&repo_root, &d, store.cas());
            let oid =
                export_to_branch(&repo_root, &view, &d.base.git_oid, &branch, &message, force)?;
            println!(
                "Exported `{target}` -> branch `{branch}` ({}) without touching working tree",
                &oid[..oid.len().min(12)]
            );
        }
        Cmd::Mcp => {
            vepo_mcp::serve_stdio(&repo_root)?;
        }
    }

    Ok(())
}
