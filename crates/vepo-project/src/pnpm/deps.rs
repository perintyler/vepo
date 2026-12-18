//! Frozen compute inputs. Validate the installation against the *whole*
//! revision before action lookup, even when a step sees only a source subset.
use super::{
    inputs,
    installation::{self, Layer},
    pinned::PinnedTools,
    Tools, Verified,
};
use crate::{compute::ComputeError, vfs_engine::image::Image};
use std::{
    collections::{BTreeMap, BTreeSet},
    path::Path,
    sync::{Arc, Mutex},
    time::Duration,
};
use vepo_core::{store::drafts::Buffers, CasStore, Delta};
use vepo_direct::VirtualView;

struct Frozen {
    layer: Layer,
    times: BTreeMap<String, Duration>,
    image: Arc<Image>,
    tools: PinnedTools,
}

#[derive(Default)]
pub(crate) struct Dependencies(Option<Arc<Frozen>>);

/// Batch-local pins. Only the first use of an installation opens and checks
/// its entire image. Later revisions must still match every package input.
#[derive(Default)]
pub(crate) struct Installations(Mutex<BTreeMap<String, Selection>>);

struct Selection {
    frozen: Arc<Frozen>,
    inputs: inputs::Files,
    revisions: BTreeSet<String>,
}

impl Installations {
    pub(crate) fn load(
        &self,
        root: &Path,
        vepo_dir: &Path,
        vepo_cas: &CasStore,
        delta: &Delta,
        installation: Option<&str>,
    ) -> Result<Dependencies, ComputeError> {
        let Some(id) = installation else {
            return Ok(Dependencies::default());
        };
        let view = VirtualView::for_delta(root, delta, vepo_cas);
        let select = || inputs::select(&view, &Buffers::new());
        let open = |files: &inputs::Files| {
            let installed =
                installation::load(&vepo_dir.join("pnpm"), id, files, &Tools::locate()?, true)?;
            let Verified::Pinned(tools) = installed.verified else {
                anyhow::bail!("virtual compute requires pinned pnpm tools")
            };
            Ok(Frozen {
                layer: installed.layer,
                times: installed.input_times,
                image: installed.image,
                tools,
            })
        };
        let deps = self.pin(id, delta.id.as_str(), select, open).map_err(|e| {
            ComputeError::Execution(format!("cannot load frozen pnpm installation: {e:#}"))
        })?;
        deps.check()?;
        Ok(deps)
    }

    fn pin(
        &self,
        id: &str,
        revision: &str,
        select: impl FnOnce() -> anyhow::Result<inputs::Files>,
        open: impl FnOnce(&inputs::Files) -> anyhow::Result<Frozen>,
    ) -> anyhow::Result<Dependencies> {
        use std::collections::btree_map::Entry;
        let mut pins = self
            .0
            .lock()
            .map_err(|_| anyhow::anyhow!("installation pins unavailable"))?;
        let selection = match pins.entry(id.to_owned()) {
            Entry::Occupied(entry) => {
                let known = entry.into_mut();
                if !known.revisions.contains(revision) {
                    anyhow::ensure!(
                        known.inputs == select()?,
                        "installation inputs changed, run prepare-pnpm"
                    );
                    known.revisions.insert(revision.to_owned());
                }
                known
            }
            Entry::Vacant(entry) => {
                let inputs = select()?;
                entry.insert(Selection {
                    frozen: Arc::new(open(&inputs)?),
                    inputs,
                    revisions: BTreeSet::from([revision.to_owned()]),
                })
            }
        };
        Ok(Dependencies(Some(Arc::clone(&selection.frozen))))
    }
}

impl Dependencies {
    pub(crate) fn pinned(&self) -> Option<&PinnedTools> {
        self.0.as_ref().map(|f| &f.tools)
    }

    // Clone only paths and references to authenticated, lazy image ranges.
    pub(crate) fn layer(&self) -> Layer {
        self.0.as_ref().map(|f| f.layer.clone()).unwrap_or_default()
    }

    pub(crate) fn times(&self) -> BTreeMap<String, Duration> {
        self.0.as_ref().map(|f| f.times.clone()).unwrap_or_default()
    }

    pub(crate) fn check(&self) -> Result<(), ComputeError> {
        // Even a tool that treats EIO as an optional dependency miss must
        // never publish outputs or cache success after a failed image read.
        if self.0.as_ref().is_some_and(|f| f.image.failed()) {
            return Err(ComputeError::Execution(
                "package image changed during execution, run prepare-pnpm".into(),
            ));
        }
        Ok(())
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::sync::atomic::{AtomicUsize, Ordering};

    #[test]
    fn concurrent_jobs_share_one_image_but_validate_each_revision() -> anyhow::Result<()> {
        let pins = &Installations::default();
        let selections = AtomicUsize::new(0);
        let opens = AtomicUsize::new(0);
        let select = || {
            selections.fetch_add(1, Ordering::Relaxed);
            Ok(inputs::Files::from([(
                "package.json".into(),
                b"{}".to_vec(),
            )]))
        };
        let open = |_: &inputs::Files| {
            opens.fetch_add(1, Ordering::Relaxed);
            Ok(Frozen {
                layer: Layer::new(),
                times: BTreeMap::new(),
                image: Image::new(tempfile::tempfile()?),
                tools: PinnedTools {
                    node: Arc::default(),
                    pnpm: Arc::default(),
                },
            })
        };
        std::thread::scope(|scope| {
            for revision in ["a", "b", "a", "b"] {
                scope.spawn(move || pins.pin("install", revision, select, open).unwrap());
            }
        });
        assert_eq!(opens.load(Ordering::Relaxed), 1);
        assert_eq!(selections.load(Ordering::Relaxed), 2);
        assert!(pins
            .pin("install", "c", || Ok(inputs::Files::new()), open)
            .is_err());
        pins.pin("install", "c", select, open)?;
        assert_eq!(selections.load(Ordering::Relaxed), 3);
        assert_eq!(opens.load(Ordering::Relaxed), 1);
        Ok(())
    }
}
