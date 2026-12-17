"""The first process of a live phase's tmux pane: `python -I -m kanban_claude.live_exec <file>`.

It reads the argv, the environment and the working directory the runner wrote (0600), deletes the
file, and execs claude there with exactly that environment: credentials never reach a command line,
nothing from the tmux server's environment reaches claude, and the pane's pid is claude's pid."""

import json
import os
import sys


def main() -> None:
    path = sys.argv[1]
    with open(path) as f:
        launch = json.load(f)
    os.unlink(path)
    os.chdir(launch["cwd"])
    os.execvpe(launch["argv"][0], launch["argv"], launch["env"])  # noqa: S606


if __name__ == "__main__":
    main()
