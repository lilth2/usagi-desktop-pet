"""Bound the native packaged smoke test and retain diagnostics on CI failure."""
import subprocess
import sys
from pathlib import Path

try:
    result = subprocess.run([sys.argv[1], '--package-check', sys.argv[2]], timeout=120)
except subprocess.TimeoutExpired:
    print('Packaged application check exceeded 120 seconds.', flush=True)
    result = None
finally:
    progress = Path(sys.argv[2]).with_suffix('.progress.log')
    if progress.exists():
        print(progress.read_text(encoding='utf-8'), flush=True)
sys.exit(result.returncode if result is not None else 1)
