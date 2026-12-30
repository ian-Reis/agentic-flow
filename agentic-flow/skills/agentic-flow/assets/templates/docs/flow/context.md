# Common context - read before any task

Every Builder reads this in full at the start of every task: it changes. Permanent rules go in the sections below; temporary priorities go only in "Current priorities" so they can be rewritten without touching the rules.

## Required reading
1. `CLAUDE.md` - architecture, commands, invariants.
2. <system doc relevant to most tasks, if any>

## Source of truth
<Where to edit. What is a mirror or generated output and must never be edited by hand.>

## Rules that break everything if ignored
- <invariant, security rule, data rule>

## How to test
| Check | Command | Mandatory when a task touches |
|---|---|---|
| Unit tests | `<command>` | anything |
| Smoke / end to end | `<command>` | <areas> |

Temporary test configuration must be reverted before a task is finished.

## Finding code
- Plain search first when you do not know the names yet, and for text, settings and data.
- If this copy has a `.codegraph/` folder: `codegraph callers "Module.fn"` and `codegraph impact "Module.fn"` before changing a shared function. Exact names, never loose sentences.
- Before deleting, renaming or changing a signature, confirm with a plain search. The index misses calls.

## Standards
<Code style, comments, naming, UI/visual standard, language of code and docs.>

## Queue and coordination
- The queue is `{{DOCS}}/flow/QUEUE.md`. Builders are normally sub-agents dispatched by the Director: the task arrives reserved and only the Director edits the queue. A Builder in its own session reserves the task (`in-progress` + name) before touching anything.
- Do not edit another Builder's prompt, or any prompt that is not yours.
- Doubt that would change the result: write it in `QUESTIONS.md` and report `blocked`. Do not guess.
- You never set `done`. The Director verifies independently and analyzes the report with the Owner first.
- Codex uses the GPT section of the skill's model-routing.md and available area roles.
- Claude Code model per tier: light = `haiku`, standard = `sonnet`, heavy = `opus`, frontier = `fable` or the strongest available. The Owner may change it here.

## Report
Template: `{{DOCS}}/reports/_TEMPLATE.md`. Full format and evidence rules: the `agentic-flow` skill, `references/report.md` (if the plugin is installed).

## Current priorities
<What comes before everything else right now, and for how long. Rewrite freely.>
