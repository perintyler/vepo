// Overlay edited paths from a pinned Vepo view onto a fresh independent Git checkout.
// Only these controlled fixtures, which do not rename entries or have linked parents.
use std::{env, fs, path::{Path,Component}, os::unix::fs::{symlink,PermissionsExt}};
use anyhow::{ensure,Result};
use vepo_core::VepoStore;
use vepo_direct::VirtualView;
fn main() -> Result<()> {
    let args: Vec<_> = env::args().collect();
    let src = env::current_dir()?;
    let dest = Path::new(&args[3]).canonicalize()?;
    let store = VepoStore::open(&src)?;
    let d = store.resolve(&args[1])?;
    ensure!(d.id.0 == args[1] && d.base.git_oid == args[2] && !d.has_conflicts());
    let view = VirtualView::for_delta(&src, &d, store.cas());
    let files = view.list_files()?;
    for rel in d.ops.iter().map(|o| o.path.as_str()).collect::<std::collections::BTreeSet<_>>() {
        ensure!(Path::new(rel).components().all(|c| matches!(c,Component::Normal(_))));
        let p = dest.join(rel);
        let parent = p.parent().unwrap();
        ensure!(parent.canonicalize()? == parent);
        if p.symlink_metadata().is_ok() { fs::remove_file(&p)?; }
        if !files.iter().any(|s| s == rel) { continue; }
        if let Some(target) = view.projected_link(rel)? {
            symlink(target,p)?;
        } else {
            let (bytes,exec) = view.read_file(rel)?.ok_or_else(||anyhow::anyhow!("missing {rel}"))?;
            fs::write(&p,bytes)?;
            fs::set_permissions(&p,fs::Permissions::from_mode(if exec {0o755} else {0o644}))?;
        }
    }
    println!("{}",serde_json::to_string(&files)?);
    Ok(())
}
