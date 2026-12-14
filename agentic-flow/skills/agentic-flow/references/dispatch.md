# Dispatching Builders and reviewing with the Owner

This is the default way work gets done. The Director does not implement, and does not ask the Owner to carry tasks to other windows: it launches each approved task as its own Builder sub-agent, on the model that fits the task, then brings the result back to the Owner.

```
Owner approves -> Director dispatches (task + model) -> sub-agent builds and writes the report
-> Director reads and verifies -> Director and Owner analyze it -> done | rework -> next task
```

## What may be dispatched

- Only `ready` tasks (approved by the Owner) whose `Needs` are `done`.
- One sub-agent per task, one task per sub-agent.
- Tasks run in parallel only when their `Areas` and environments (same running editor, database, working tree) do not collide.
- Not while `HANDOFF.md` or an `in-progress` row says someone else holds the area.

## Steps

1. Re-read the task file. The sub-agent knows only what is written: if the prompt is not enough, fix it first.
2. Pick the model from the task's `Model tier` (`model-routing.md`; the project's `context.md` may override the mapping). Use the active client's routing rules. Record inherited settings as inherited when the actual model is unknown.
3. Reserve the row: status `in-progress`, Builder `builder-<ID> (<model>)`.
4. Launch it with the sub-agent tool. In Codex use the available agent tool and area role, following `model-routing.md`. In Claude Code: `Agent` with `subagent_type: "general-purpose"`, `model` set to the tier's model, a short `description`, and the kickoff prompt below. Independent tasks go in one message so they run together.
5. Tell the Owner what was launched: task, model and why that tier.
6. Wait. Do not do the task yourself, do not touch its areas, never predict or invent its result.

## Kickoff prompt

```
You are a Builder of the project <name>, dispatched by the Director for task <ID> only.
Read `<flow>/flow/context.md` in full, then `<flow>/tasks/<ID>-<slug>.md`.
Follow the Builder loop of the agentic-flow method (<path to its SKILL.md>), with these differences:
- The task is already reserved. Do not edit QUEUE.md: the Director owns it.
- Do only this task. Do not take another.
- You cannot ask the Owner. If a doubt would change the result, or a step needs the Owner,
  write it in `<flow>/flow/QUESTIONS.md`, report what you did, and stop.
- Write the report in `<flow>/reports/YYYY-MM-DD-<ID>-<slug>.md`, with your model in its header.
Your final message (the Director reads it and the report, nothing else): verify or blocked,
the report path, the results with their key numbers, what was not verified, what the Owner must do.
```

Add only what the files do not hold (for example the Owner's language, or how to reach the environment). Do not paste the Director's theory of the answer: an agent handed a hypothesis tends to confirm it.

## When the sub-agent returns

1. **Read the report file.** The final message is a summary, not evidence.
2. Set the row to `verify`, or `blocked`.
3. **Verify independently:** re-run checks, read back, sample. A sub-agent's "done" is a claim.
4. **Analyze it with the Owner.** Present, in a few lines and in the Owner's language:
   - task and model used
   - what was delivered
   - what you checked yourself and how, and what failed
   - what was not verified
   - decisions the Builder took, so the Owner can reverse them
   - what only the Owner can do
   - your recommendation: `done` or `rework`, with the reason
5. **Wait for the Owner.** Then set `done` (move the prompt to `tasks/done/`) or `rework` (write the reason).
6. Dispatch the next eligible task that is already `ready`.

## Rework and blocked

- `rework`: reuse the same Builder with the failing check and expected result. Escalate per model-routing.md when needed.
- `blocked`: take the question to the Owner, record the answer, set `ready`, dispatch again pointing to the earlier report.

## Without sub-agents

If there is no tool to launch agents, or the Owner prefers to run Builders in their own windows, use the phrase in `roles.md` (the Builder then reserves its task and sets `verify` itself). With neither, use solo mode. The review with the Owner is the same in all three.
