# Code graph (optional tool)

An index of the code that answers "who calls this?" and "what breaks if I change it?" in one call, instead of many searches and file reads. The flow works without it. The tool described here is [CodeGraph](https://github.com/colbymchenry/codegraph) (`codegraph`, local, no account); another indexer can take its place under the same rules.

**It adds to plain search, it does not replace it.** An index misses calls it cannot resolve and answers with the same confidence.

## When it pays

| Project | Use it? |
|---|---|
| Under about 300 source files, or mostly documents | no: plain search is enough |
| Larger, with functions called from many places | yes |
| Several Builders changing shared code | yes, on the branch they start from |
| A language the tool does not parse | no |

`scripts/graph.py check <project-dir>` counts the files and says which row applies. Installing the tool is the Owner's decision, asked once.

## Set up

1. `python <skill-dir>/scripts/graph.py init <project-dir>` builds the index in `.codegraph/`, kept out of git.
2. `python <skill-dir>/scripts/graph.py measure <project-dir>` compares it with a text search on a sample of functions. Write the number and the tool's version in `docs/flow/context.md`, under "Finding code". **Under 60 %, do not use it for callers.** The text side also counts comments and namesakes, so the real share is somewhat higher: 70 % by this script was 78 % by a careful count, and 86 % outside the tests.
3. Measure again after an upgrade of the tool.

The index costs disk in every working copy (about 100 KB per source file in one large project). Index the integration copy and the copy where most work happens, not every worktree. Never ask the index of another copy about code that changed in yours.

**Look at what an install or upgrade changes.** CodeGraph 1.6.7 turns on a hook in the user's Claude Code settings (`UserPromptSubmit`, `codegraph prompt-hook`) that adds context to each message about code. In the project above that was about 7 KB per question, and the files were the wrong ones. Tell the Owner, and keep it only if it proves itself.

## Ask it well

| Question | Do |
|---|---|
| Who calls `Module.fn`? What does a change reach? | `codegraph callers "Module.fn"`, `codegraph impact "Module.fn"` |
| Read some functions and how they connect | `codegraph explore "Name1 Name2 Name3"`, or the MCP tool with the same exact names |
| Circular imports | `codegraph cycles`, then open both files: it can take two files with the same name for one (3 of 3 were false in one project) |
| "How does the payment work?" | plain search or the project's docs first, to learn the names; then the graph with those names |
| Text, settings, data files, names built at run time | plain search |

- **Exact names, never loose sentences.** Loose questions returned files from other areas.
- **Before deleting, renaming or changing a signature:** confirm with a plain search of the name, then run the tests. An empty answer from the graph is not proof that nobody uses it.
- **Never use it to skip tests.** `codegraph affected` suggests tests to run first; the ones the project requires still run.
- Stop when you have the answer. One long answer costs as many tokens as reading several files.

## Prove that it saves

After about ten tasks compare the tokens and the rework of tasks of the same kind, with and without it. Keep, change or remove the rule by that result. To remove it: `codegraph uninit <project-dir>` and delete the "Finding code" lines.
