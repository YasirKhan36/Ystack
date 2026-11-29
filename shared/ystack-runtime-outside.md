# Ystack runtime: outside T3 Code

Read this when the T3 tools are not listed. Everything else in the [runtime rules](ystack-runtime.md) still applies.

Use the first allowed route that can run the model you need:

1. **A native subagent that can run that model.** Claude Code and Codex subagents run their own family. Cursor, OpenCode, and GitHub Copilot can pick models from several providers, so their subagents can run any roster model the account offers. Gemini CLI and Pi subagents run whatever model they are configured with.
2. **The model's CLI.** For a row with its own route, run the command it names the same way. Write the brief to a file, start the command in the background, and read the output file when the process exits. Do not poll. These work from any harness that can run shell commands.
   - GPT Sol: for a review, run from the exported snapshot with the isolated reader permission profile so it can read only that folder and loads no user config or rules: `codex -a never exec --ignore-user-config --ignore-rules --ephemeral --skip-git-repo-check -C <snapshot> -m <sol-model> -c 'model_reasoning_effort="<effort>"' -c 'default_permissions="ystack_reader"' -c 'permissions.ystack_reader.filesystem={":minimal"="read",":workspace_roots"="read"}' -c 'permissions.ystack_reader.network.enabled=false' -o <out.md> - < <brief.md>`. For other work, use `codex exec -m <sol-model> -c 'model_reasoning_effort="<effort>"' -s read-only -C <repo> --skip-git-repo-check -o <out.md> - < <brief.md>`. Find the binary with `command -v codex`; the ChatGPT desktop app also bundles one at `/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex`. Sol model IDs are listed in `~/.codex/models_cache.json`. Use `-s workspace-write` only when the brief authorizes edits.
   - Claude Opus: `cd <folder> && claude -p --model <opus-model> --effort <effort> --output-format text < <brief.md> > <out.md>`. `claude -p` works in the current folder and denies shell commands and reads outside it without an allow rule. For a review, run it from the exported snapshot, not the repo, and pass `--tools "Read,Grep,Glob" --strict-mcp-config --disallowedTools "mcp__*"`.
3. If no allowed route works, say which member is missing and keep any completed feedback as partial.

| Harness | Question tool | Subagents |
|---|---|---|
| T3 Code | its own | `delegate_task` |
| Claude Code | `AskUserQuestion` | Agent/Task tool |
| Codex | `request_user_input` | native subagents |
| Cursor, Gemini CLI, OpenCode, Copilot CLI, Pi | the harness's own, else ask in the reply | native subagents where offered |

For PRs outside T3, use the watcher bundled with `babysit`.
