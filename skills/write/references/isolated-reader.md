# Sandboxed CLI route for the cold reader

Use this when the harness has no subagent that can be kept away from the source checkout. It runs the Codex CLI with a permissions profile that can read only a temporary folder. Swap in another CLI with equivalent isolation if your cold reader isn't a GPT model.

```bash
codex -a never exec --ignore-user-config --ignore-rules --ephemeral \
  --skip-git-repo-check -C "$reader_dir" -m "$model" \
  -c "model_reasoning_effort=\"$effort\"" -c 'default_permissions="ystack_reader"' \
  -c 'permissions.ystack_reader.filesystem={":minimal"="read",":workspace_roots"="read"}' \
  -c 'permissions.ystack_reader.network.enabled=false' - < "$reader_brief"
```

Set `model` and `effort` to the resolved reader model ID and its CLI effort value. Use a temporary `reader_dir` outside the source checkout, with no links to the source. Before sending the draft, verify that the profile can read inside `reader_dir` and is denied reads from the source directory. An unsupported profile leaves the check incomplete.
