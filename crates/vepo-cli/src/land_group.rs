//! Resolve all approved source revisions together. A queue report can supply the
//! names and IDs, but the proposed commit still needs fresh inline verification.
use anyhow::{ensure, Context, Result};
use std::collections::HashSet;
use std::path::Path;
use vepo_core::{store::ReadPins, Delta, DeltaId, StoreError, VepoStore};

pub struct Group<'a> {
    bindings: Vec<(String, DeltaId)>,
    // Keep the input closures and repaired candidate alive until after CAS.
    _pins: ReadPins<'a>,
}

pub fn stale(reason: impl std::fmt::Display) -> anyhow::Error {
    eprintln!("[vepo land] STALE_DELTA: {reason}; nothing was landed");
    crate::CliExit::new(4, vepo_core::events::Outcome::CommandFailed).into()
}

impl<'a> Group<'a> {
    pub fn prepare(
        root: &Path,
        store: &'a VepoStore,
        target: &str,
        specs: &[String],
        head: &str,
    ) -> Result<(Delta, Self)> {
        ensure!(
            specs.len() >= 2,
            "repeat --verified-input for each of at least two named Deltas"
        );
        let mut seen = HashSet::new();
        let mut bindings = Vec::with_capacity(specs.len());
        for spec in specs {
            let (name, id) = spec
                .rsplit_once('=')
                .context("expected --verified-input NAME=FULL_ID")?;
            ensure!(
                !name.is_empty() && seen.insert(name),
                "empty or duplicate --verified-input name"
            );
            ensure!(
                id.len() == vepo_core::DELTA_ID_LEN && id.bytes().all(|b| b.is_ascii_hexdigit()),
                "expected a full Delta ID for {name}"
            );
            bindings.push((name.to_owned(), vepo_core::HashId(id.to_owned())));
        }
        ensure!(
            bindings[0].0 == target,
            "land target must match the first --verified-input"
        );
        let names: Vec<_> = bindings.iter().map(|(name, _)| name.as_str()).collect();
        let (inputs, pins) = store.retain_inputs(&names).map_err(|e| match e {
            StoreError::NotFound(_) | StoreError::AmbiguousPrefix { .. } => stale(e),
            _ => e.into(),
        })?;
        for (delta, (name, id)) in inputs.iter().zip(&bindings) {
            // Resolution also accepts raw IDs. Require a live, named ref here.
            if delta.id != *id || store.get_ref_id(name)?.as_ref() != Some(id) {
                return Err(stale(format_args!("ref `{name}` no longer points to {id}")));
            }
            if delta.base.git_oid != head {
                return Err(stale(format_args!(
                    "ref `{name}` is not based on the expected HEAD"
                )));
            }
            ensure!(
                !delta.has_conflicts(),
                "UNRESOLVED_CONFLICTS: input `{name}`"
            );
        }
        let _publication = store.acquire_pub_lock()?;
        let candidate =
            vepo_direct::compose_pinned(root, store, &inputs, &names, None, "vepo-land")?;
        pins.keep(&candidate)?;
        Ok((
            candidate,
            Self {
                bindings,
                _pins: pins,
            },
        ))
    }

    pub fn refs(&self) -> Vec<(&str, &DeltaId)> {
        self.bindings
            .iter()
            .map(|(name, id)| (name.as_str(), id))
            .collect()
    }
}
