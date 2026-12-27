# PriceLabs Analyzer

Check nightly prices, availability and minimum stays using a file or your own PriceLabs connection.

## Paste into Claude Code

~~~text
https://github.com/Solnest-AI/skool-pricelabs-analyzer
Set this up for me using the latest release and CLAUDE.md. Find any existing installation first. Run the fictional example only, show me the result and explain how to use my own inputs. Do not connect a live account, send anything, change prices or publish.
~~~

[Installation instructions](CLAUDE.md) · [Use your own account or files](START%20HERE.md) · [Updates and recovery](UPDATE.md) · [Latest release](https://github.com/Solnest-AI/skool-pricelabs-analyzer/releases/latest)

Use Python 3.13 via uv and Bash (Git Bash on Windows). Setup runs a local test and registers the shared Solnest update check at Claude Code startup. It does not start live work. No secret belongs in a chat, a public repository or a shared folder. Keep a secure backup of private settings.

For a one-time test without installing the update hook, extract the tagged source and run `uv run --no-project --python 3.13 python -B practice.py` inside it. The practice run is offline once Python is available.

## After installation

From the installed folder run `uv run --no-project --python 3.13 python -B analyze.py example.json`. For HTML-only previews omit the PDF or PNG flag if present. Read START HERE.md before using real data.
