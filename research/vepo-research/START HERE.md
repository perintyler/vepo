# Seven independent Vepo goals

Start each role in its own fresh Terminal tab. Run one line, paste the copied goal into Codex using Command-V and submit it before running the next line. Verify the role and active goal. The launcher uses the shared macOS clipboard. Launch one role at a time. The launcher locks shared startup until check-in succeeds or the launcher exits. Checked-in sessions can work concurrently.

    ~/repos/vepo-research/start director
    ~/repos/vepo-research/start usability
    ~/repos/vepo-research/start algebra
    ~/repos/vepo-research/start possibility
    ~/repos/vepo-research/start computation
    ~/repos/vepo-research/start foundations
    ~/repos/vepo-research/start lean

For an unrestricted session append --dangerously-bypass-approvals-and-sandbox to the start or resume command each time. This disables Codex approvals and sandboxing for that invocation and leaves shared files and credentials accessible. Research rules and spending limits still apply. If the clipboard fails, paste the matching PROMPT.txt manually.

Launch order is optional. Director first helps schedule remote work. New sessions wait for the pasted goal. Resume sends a check-in prompt automatically. The seven PROMPT.txt files hold the complete /goal commands. If needed copy one again with the following.

    ~/repos/vepo-research/start algebra --copy

Each launcher acquires a per-role lock, opens a dedicated Vepo Slot on its existing Delta and supplies the research folder as an additional working directory. Sessions share filesystem permissions. Their independence depends on following the charter. Slots are temporary. Do not rely on the same slot number next time. Respond to normal Codex trust prompts after checking the directory.

## Resume and recovery

Use the thread UUID recorded in the role's RESUME.md or shown by Codex on exit. Do not rely on the most recent conversation or an old Slot path. For example, replace THREAD_UUID below.

    ~/repos/vepo-research/start algebra --resume THREAD_UUID

Confirm the resumed session is in the correct current Slot and inspect the existing goal before adding any prompt. An initial launch requires the designated baseline. Every resume requires renewed check-in before edits. The first successful check-in binds a role to a thread in Operations/Threads/. Resume requires that UUID and the last confirmed exit head. If the thread is unavailable or the saved head has moved, review the role’s RESUME.md, last exit receipt, active Slots and ref log. For deliberate recovery after confirming there is no other writer, run the launcher with --fresh and paste the role goal. First check-in replaces the binding, preserving previous receipts. Never run two writers for one role. After an interruption check vepo slot ls, the active process and the saved ref before retrying. Never force-remove a workspace. The launcher requests normal Vepo capture on clean exit. Researchers must still save at checkpoints.

## Roles and shared policy

Read CHARTER.md for independence, inboxes, research standards, progressive exchange and publication boundaries. BASELINE.md identifies controls. Operations/RUNBOOK.md governs resource use. The Director owns STATUS.md and V - Director/MISSION.md. Each researcher reads its own mission and the common documents. The Director does not launch the other sessions. Usability is an optional, independent engineering session and never blocks the four-way research exchange. It has no deployment or budget authority. Historic launch instructions under Prior Research are superseded.

To check identity, run `python3.13 -B "$HOME/repos/vepo-research/Tools/verify.py" --role ROLE` from the assigned Vepo Slot. Add `--resume` after progress. The Director can omit `--role` for the shared ref inventory. The verifier compares the two immutable Vepo controls directly. Vepo resolves the controls from your working directory, so keep the Slot as your working directory when invoking the script by its absolute path. To test an inactive role's workspace without starting a model use the launcher with `--test`. No launchers or monitors run as daemons.

## Check that research is using Vepo

Run ~/repos/vepo-research/usage for live role summaries and ~/repos/vepo-research/usage --tests for the separate setup population. Read Operations/TELEMETRY.md for limitations. Research launch settings apply only to these commands. All four research sessions request GPT-6.3 Astra High. Director requests GPT-6.2 Sol High and Usability requests GPT-6.2 Sol Medium. Research and support sessions request concurrency limits of three and two respectively. No version upgrade automation is installed.

Start one role first. The lead reads vepo.toml using vepo_read on its named Delta and runs ~/repos/vepo-research/check-in ROLE FULL_ID using the returned delta_id. Confirm its live model, effort and two working telemetry channels with ~/repos/vepo-research/usage ROLE. Launch the remaining sessions once this works. For minimal overhead, start the four researchers and Director, then bring up Usability when there are live events or a specific integration issue. Usability can pause between issues. Director, Usability and Lean are outside the exchange barrier.

See Operations/SETUP AUDIT.md for the test scope and limitations.

Lean is an independent verification session. It uses only released reports and never gates the four-lead exchange. See VII - Lean/MISSION.md.
