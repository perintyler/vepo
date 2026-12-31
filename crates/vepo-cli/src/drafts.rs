use anyhow::{Context, Result};
use clap::Subcommand;
use std::{io::Read, path::Path};
use vepo_direct::drafts::{Request, Splice};

#[derive(Subcommand)]
pub enum Command {
    /// Show private drafts, their current tokens and pinned base Delta IDs.
    List,
    /// Start from a saved Delta ref or ID.
    Start {
        name: String,
        #[arg(long)]
        from: String,
    },
    /// Return UTF-8 text, offsets, mode and a token for subsequent edits.
    Read {
        name: String,
        path: String,
        #[arg(long)]
        start_line: Option<usize>,
        #[arg(long)]
        end_line: Option<usize>,
    },
    /// Replace disjoint ranges atomically. Supply a JSON array on stdin or in --edits FILE.
    Edit {
        name: String,
        #[arg(long)]
        token: String,
        #[arg(long, default_value = "-")]
        edits: String,
    },
    /// Checkpoint shared edits privately and start an independent child.
    Fork {
        name: String,
        child: String,
        #[arg(long)]
        token: String,
    },
    /// Create a new Delta ref from this draft, retaining the draft.
    Publish {
        name: String,
        target: String,
        #[arg(long)]
        token: String,
    },
    /// Undo the last edit since start, fork or publication.
    Undo {
        name: String,
        #[arg(long)]
        token: String,
    },
    /// Delete this private draft and its undo history.
    Drop {
        name: String,
        #[arg(long)]
        token: String,
    },
}

pub fn splices(source: String) -> Result<Vec<Splice>> {
    let mut input = String::new();
    if source == "-" {
        std::io::stdin().read_to_string(&mut input)?;
    } else {
        input = std::fs::read_to_string(&source)
            .with_context(|| format!("cannot read edits file {source}"))?;
    }
    serde_json::from_str(&input).context("expected JSON array of {path,content,start_byte,end_byte} or {path,content,start_line,end_line}")
}

pub fn run(repo: &Path, cmd: Command) -> Result<()> {
    let request = match cmd {
        Command::List => Request::List,
        Command::Start { name, from } => Request::Start { name, from },
        Command::Read {
            name,
            path,
            start_line,
            end_line,
        } => Request::Read {
            name,
            path,
            start_line,
            end_line,
        },
        Command::Edit { name, token, edits } => Request::Edit {
            name,
            token,
            edits: splices(edits)?,
        },
        Command::Fork { name, token, child } => Request::Fork { name, token, child },
        Command::Publish {
            name,
            token,
            target,
        } => Request::Publish {
            name,
            token,
            target,
        },
        Command::Undo { name, token } => Request::Undo { name, token },
        Command::Drop { name, token } => Request::Drop { name, token },
    };
    println!(
        "{}",
        serde_json::to_string(&vepo_direct::drafts::run(repo, request)?)?
    );
    Ok(())
}
