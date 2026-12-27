from pathlib import Path
import os
import subprocess
import sys

os.umask(0o077)
root = Path(__file__).resolve().parent
(root / "private").mkdir(mode=0o700, exist_ok=True)
subprocess.run([sys.executable, "-B", "practice.py"], cwd=root, check=True, timeout=60)
