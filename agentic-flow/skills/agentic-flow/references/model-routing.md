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
- Failed twice with a model: go up one tier and include the failure report in the new prompt, so the stronger model starts from what was learned.
- The Director decides "is it done" itself; do not delegate verification to a lighter tier that cannot judge it.

Record the tier in the task header (`Model tier`, required) so the Owner can see and change it before approving.

## Applying it at dispatch

- Pass the model explicitly on every launch. A sub-agent launched without one inherits the Director's model, so a mechanical task runs on an expensive model and nobody notices.
- Set a reasoning effort only when the project's `context.md` defines one for the tier. A project may override this whole table there.
- The model used goes in the queue's Builder cell and in the report header.
