# Running many Builders at once

Read this when more than about five agents will run together. The number of agents is a result, not a goal: it grows when the work can be proven without the Director reading every line, and shrinks when results pile up unread.

## Trust first, agents last

Trust belongs to a **kind of work** ("offline Luau rules", "UI in the running editor"), not to the whole project. Each kind climbs one step at a time.

| Step | What runs | To climb |
|---|---|---|
| 1. Watched | 1 to 5 Builders; the Director reads diffs and corrects | a verification recipe exists and has caught a planted mistake |
| 2. Proven | a wave of Builders in their own copies; the Director reads evidence and samples diffs | about ten tasks in a row accepted without rework |
| 3. Unattended | work also starts by itself from a signal (bug report, failed check, nightly audit) | failures are found by checks and not by people |
| 4. Self-joining | small, reversible changes join the **integration branch** by themselves when every check is green | stays here; one escaped bug sends that kind back to step 2 |

Step 4 never covers publishing, pushing, money, saved data, security, deletion or anything the project reserves for the Owner.

## Verification is what sets the limit

Without it the Director is the verifier, and the bottleneck.

- **A recipe per area**, in `docs/systems/` or `context.md`: how to start the thing, reach the feature, what to measure, what a failure looks like. Include a **feature map**: feature name -> how to reach it -> files -> what to read on screen. An agent that cannot find a feature cannot check it.
- **Three verdicts:** `PASS`, `FAIL`, `BLOCKED`. Missing access, login, data or environment is `BLOCKED`, never `PASS`. A build that finishes, or an agent saying "done", proves nothing.
- **Test the recipe itself** with a planted mistake before trusting it.
- **Fresh eyes for risky work:** another agent, on another model when possible, gets the change and the criteria, not the Builder's conclusion.

## A mistake becomes a check

The second time the same correction is written, stop writing it. Choose the hardest form that fits:

1. an automatic check that fails (lint, spec, border count, build gate);
2. a script that does the step, so nobody does it by hand;
3. a line in the recipe or prompt template;
4. advice in a document (weakest: agents forget advice, not a failing check).

Record in the report which form was chosen.

## Choosing the wave

`scripts/wave.py <project-dir>` reads the queue and prints which `ready` tasks can start now, and what holds the others. It chooses nothing about value: order the queue first.

- **One writer per area.** `area (read)` marks a reader; readers do not collide with each other.
- **Scarce environments are slots**, not areas: a running editor, a phone, a database, a paid quota. `--slots studio=2` lets two tasks hold it. Do everything offline first, and enter the slot with a written list of what to look at.
- **Mix kinds of work:** builders, reviewers, research and audits rarely collide. When code areas are full, fill the wave with read-only work that prepares the next decision.
- **Measure the machine** before and after a wave (free memory, CPU, disk). Agents are light; the programs they open are not.

## Copies and joining

- One worktree and one branch per Builder. Nobody works in the folder where the Owner or another session has changes.
- **Small pieces:** one branch does one describable thing. It is easier to prove, join and undo.
- **One integrator**, who is the Director or a single Builder, joins into an integration branch in a known order, rehearsing first (`git merge-tree`). Builders branch from its newest head and never rewrite its history.
- **Checks run again on the joined tree.** Two green branches can make a red one.
- Large folder moves are a repeatable script, run once when the lanes are quiet.
- Join often. A finished branch that waits becomes a conflict.

## Keeping the Director free

- **Hand-back in at most 30 lines:** verdict, commit and branch, key numbers, not verified, what only the Owner can do. Detail stays in the report file.
- **The next task is written before the wave ends.** A Builder that returns gets work that is already `ready`; reuse it when its context still helps, start fresh when it does not.
- **Area leads:** past roughly 15 Builders, one agent per area receives the hand-backs of that area, checks them against the recipe and returns one summary. A lead adds no authority: it cannot approve on behalf of the Owner or the Director.
- **Silent stall:** if a Builder shows no progress for a long while, read its last step and unblock it. Do not start a duplicate.
- **Stop growing when** three or more hand-backs wait unread, rework passes one in five, the same conflict happens twice, or the machine has no room. Finish and join before launching more.

## Signals that start work by themselves

Only at step 3, only read-only or on an own branch, always with a limit of time and cost: night audits (dead code, size, security, slow checks), a failed check opening its own diagnosis, a daily summary of what was joined. Each reports; none publishes.

## What to measure each day

Delivered and accepted, rework rate, time a result waits to be read, escaped bugs, cost. If acceptance does not rise with the number of agents, the extra agents are waste.

## Where this comes from

Public talks and essays of engineers who run large fleets (Lauren Tan, 2026; Lingxi Li, 2026), read through transcripts and summaries, plus this method's own projects. "50 agents" is a caption, not a measurement: sources give 2 to 3 local agents plus cloud ones, or 10 to 20, for one person, and 200 cloud agents for a laboratory with no token limit. The numeric thresholds above are starting points of this method, not findings: adjust them with your own measurements.
