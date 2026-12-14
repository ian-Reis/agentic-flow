# Model routing

Every task gets a tier, and the Director launches its Builder sub-agent on that tier's model. Use the cheapest model that can do the task; move up a tier when the task requires judgment, not just execution. Skip routing only when a single model is available or the Owner picks the model.

| Tier | Task shape | Examples | Claude Code `model` |
|---|---|---|---|
| Light | Mechanical, read-only | inspect a tree, read files back, summarize logs, list properties | `haiku` |
| Standard | Implementation that is fully specified | build a module from a given interface, bootstrap scripts, configuration edits, QA runs and captures | `sonnet` |
| Heavy | The builder must *decide how* something should behave | tuning, algorithms, tricky refactors, anything with feel or performance trade-offs | `opus` |
| Frontier | Hard decisions or opaque bugs | new architecture, instability with no clear cause, conflicting requirements | `fable`, or the strongest the session offers |

Rules of thumb:

- If the prompt dictates exactly what to write, a Standard tier or lower is enough.
- If the agent must choose the approach, use Heavy or higher.
- After two distinct reasoning failures, go up one tier and include the failure report in the new prompt, so the stronger model starts from what was learned.
- The Director decides "is it done" itself; do not delegate verification to a lighter tier that cannot judge it.

Record the tier in the task header (`Model tier`, required) so the Owner can see and change it before approving.

## Claude Code dispatch

- Pass the model explicitly on every launch. A sub-agent launched without one inherits the Director's model, so a mechanical task runs on an expensive model and nobody notices.
- Set a reasoning effort only when the project's `context.md` defines one for the tier. A project may override this whole table there.
- The model used goes in the queue's Builder cell and in the report header.

## Codex dispatch (GPT)

Use the project's GPT mapping if present. Claude aliases apply only to Claude Code. Check the session's model list once per batch when available. Match capabilities first. The following IDs are candidates only when advertised. Never invent a model or effort.

| Tier | Preferred available model | Effort | Use |
|---|---|---|---|
| Light | `gpt-6-luna` | low | Bounded extraction, clerical updates, log filtering |
| Standard | `gpt-6.2-sol` | low or medium | Specified coding, tests, routine automation |
| Standard visual | `gpt-6.1-terra` | low or medium | Screenshot comparison and UI inspection |
| Heavy | `gpt-6.2-sol` for well-scoped code, `gpt-6.3-astra` for ambiguity | high | Cross-module fixes, concurrency, design trade-offs |
| Frontier | `gpt-6.3-astra` | high | Unresolved architecture or hard diagnosis. Reserve xhigh for a specific unresolved question. |

- Select an area role first. Respect its tool limits and configured effort. Only pass model overrides when explicitly authorized and supported. Otherwise inherit the model, choosing a supported effort if possible. If a candidate is missing, use an available equivalent or inherit. Avoid launching a second agent just to change effort.
- For each approved queue task, send one Builder the ID, owned paths, constraints, acceptance checks and brief paths. Use fresh context (`fork_turns="none"` where supported) for self-contained work. Include applicable user restrictions explicitly. Never forward a transcript, secrets or a whole log.
- Start with one Builder. Parallelize independent deliverables only if it saves time and avoids shared files, test environments and repeated exploration. Builders do not recursively delegate. Reuse the same agent for follow-ups.
- Return status, changed paths, checks with key numbers, blockers and a report link in about 100 words. Keep required evidence in the report. The Director reviews the diff and independently checks the riskiest claim. Avoid repeating the full suite unless required or invalidated.
- For tool, access or missing-input failures, fix the prerequisite. For reasoning failures, send the smallest reproducer and what failed. Escalate only the unresolved part. Record observed usage when available. Never estimate savings as measured.
