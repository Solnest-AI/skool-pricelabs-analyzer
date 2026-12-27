# PriceLabs Analyzer | Solnest AI

When a member pastes https://github.com/Solnest-AI/skool-pricelabs-analyzer with a setup request, perform the setup for them. Use their own machine and credentials. Never ask for a secret in chat.

1. Locate the existing installation at `~/solnest/str-tools/pricelabs-analyzer`. Preserve private/, output/ and any edits. Explain the shared update hook. Check uv, Python 3.13 and Bash. Use Git Bash on Windows. Never modify or delete another tool.
2. Resolve [PriceLabs Analyzer latest](https://github.com/Solnest-AI/skool-pricelabs-analyzer/releases/latest) to its version tag and extract the GitHub source archive into a fresh temporary directory with dotfiles. Use that release's root folder containing member-release.json. Read CLAUDE.md. Avoid a second installation or copying over the working folder.
3. Run `uv run --no-project --python 3.13 python -B classroom.py install` there. This verifies release files, installs at the standard location, runs practice and registers the shared Claude Code session-start update check. If a setup check fails, preserve existing files and explain the specific error.
4. Switch to the installed location printed by setup. Read START HERE.md, SKILL.md, UPDATE.md and any personal instructions in ~/.solnest/skool-pricelabs-analyzer/my-instructions.md. Use `uv run --no-project --python 3.13 python -B` for the Python commands in these guides.
5. Demonstrate `analyze.py example.json`. If the optional export browser is unavailable, use the HTML output. Explain the results and private settings. Stop after the fictional demo. No account requests, paid calls, publication or service activation during setup.
