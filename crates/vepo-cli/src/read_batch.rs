//! Serialize only after the shared reader has released its publication guards.
use anyhow::Result;
use serde::Serialize;
use std::io::{self, Write};
use std::path::Path;
use vepo_direct::read_batch;

fn write(batch: impl Serialize) -> Result<()> {
    let mut out = io::BufWriter::new(io::stdout().lock());
    serde_json::to_writer(&mut out, &batch)?;
    writeln!(out)?;
    out.flush()?;
    Ok(())
}

pub fn run(root: &Path, deltas: Vec<String>, paths: Vec<String>) -> Result<()> {
    write(read_batch::saved(root, deltas, paths)?)
}

pub fn run_group(root: &Path, group: String, names: Vec<String>, paths: Vec<String>) -> Result<()> {
    write(read_batch::group(root, group, names, paths)?)
}
