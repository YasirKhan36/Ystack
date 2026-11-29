# Browser companion

A local server that shows HTML screens in the user's browser and records their clicks. Use it only when the harness has no preview or artifact tool of its own and a question is visual ("Which of these layouts feels right?"), not conceptual ("What kind of wizard do you want?"). Ask the user before starting it.

## Start

Run from this skill's folder:

```bash
bash scripts/start-server.sh --project-dir /path/to/project --open
# {"type":"server-started","port":52341,"url":"http://localhost:52341/?key=ab12…",
#  "screen_dir":".../.ystack/brainstorm/<id>/content","state_dir":".../<id>/state"}
```

- Save `screen_dir` and `state_dir`. If you lost stdout, read `<state_dir>/server-info`.
- Give the user the **complete** `url`, including `?key=…`. The server rejects requests without the key.
- `--project-dir` keeps screens in `.ystack/brainstorm/` across restarts and reuses the port. Without it they go to `/tmp`. Keep `.ystack/` out of Git through `.git/info/exclude`, not a tracked `.gitignore`.
- The server must outlive the tool call. It backgrounds itself in Claude Code and switches to foreground under Codex (`CODEX_CI`). Where the harness reaps detached processes, add `--foreground` and run the command with the harness's background option (`run_in_background` in Claude Code, also needed on Windows).
- Remote or container setup: add `--host 0.0.0.0 --url-host localhost`. The server speaks plain HTTP/WebSocket for local or port-forwarded loopback access (HTTPS reverse proxies are not supported).
- It exits after 4 hours idle (`--idle-timeout-minutes` changes this).

## Each screen

1. Check `<state_dir>/server-info` exists and `<state_dir>/server-stopped` does not. If stopped, rerun the same start command; the open tab reconnects.
2. Write a new file in `screen_dir` with your file tool, never `cat` or a heredoc. Use a new semantic name each time (`layout.html`, then `layout-v2.html`); the newest file is served.
3. Tell the user the URL, what the screen shows, and to answer in the terminal. End the turn.
4. Next turn, read `<state_dir>/events` (JSON lines, cleared on each new screen) and merge it with their message. The terminal message is primary; the last `choice` is usually the final pick. No events file means they did not click.
5. When the next question is not visual, push a waiting screen so a resolved choice does not linger:

```html
<div style="display:flex;align-items:center;justify-content:center;min-height:60vh">
  <p class="subtitle">Continuing in terminal...</p>
</div>
```

## Content

Write a fragment; the server wraps it in `scripts/frame-template.html` (theme, header, click handling). A file starting with `<!DOCTYPE` or `<html` is served as-is.

```html
<h2>Which layout works better?</h2>
<p class="subtitle">Consider readability and hierarchy</p>
<div class="options">
  <div class="option" data-choice="a" onclick="toggleSelect(this)">
    <div class="letter">A</div>
    <div class="content"><h3>Single column</h3><p>Focused reading</p></div>
  </div>
  <div class="option" data-choice="b" onclick="toggleSelect(this)">
    <div class="letter">B</div>
    <div class="content"><h3>Two column</h3><p>Sidebar navigation</p></div>
  </div>
</div>
```

Other classes: `options[data-multiselect]`, `cards` > `card` (`card-image`, `card-body`), `mockup` (`mockup-header`, `mockup-body`), `split` for side by side, `pros-cons` (`pros`, `cons`), wireframe parts `mock-nav`, `mock-sidebar`, `mock-content`, `mock-button`, `mock-input`, `placeholder`, and text helpers `subtitle`, `section`, `label`. The template's CSS is the full reference.

Show 2–4 options per screen, put the question on the page, and match fidelity to the question: wireframes for layout, polish only for polish questions.

## Stop

Stop the server when the visual part of the conversation is done. Keep it open between turns only while the user is still comparing screens. On supported systems it also stops when the launching harness process exits. The idle timeout covers sessions where the harness owner cannot be tracked.

```bash
bash scripts/stop-server.sh <session_dir>   # the folder holding content/ and state/
```

Screens under `--project-dir` are kept; `/tmp` sessions are deleted.
