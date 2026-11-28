# Launching outside T3

These commands change between CLI versions. Run `<cli> --help` first and use what it lists.

- **Claude Code background agent.** At the time of writing: `claude --bg --name "<descriptive name>" "<prompt>"`. It starts in the current directory and returns at once; the user manages it with `claude agents`. Point the prompt at the brief: `"Read <brief path> and continue the work it describes."`

Report the job name or session ID the command prints. If the command is missing or fails, say which and keep the brief.
