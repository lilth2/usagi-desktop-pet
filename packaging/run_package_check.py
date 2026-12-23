"""Bound the native packaged smoke test and retain diagnostics on CI failure."""
import subprocess
import sys
from pathlib import Path

try:
    executable = Path(sys.argv[1]).resolve()
    output = Path(sys.argv[2]).resolve()
    # Use the same native executable entry point as the previously passing
    # macOS 15 release. The LaunchServices experiment did not fix macOS 26.
    command = [str(executable), '--package-check', str(output)]
    result = subprocess.run(command, timeout=120)
except subprocess.TimeoutExpired:
    print('Packaged application check exceeded 120 seconds.', flush=True)
    result = None
finally:
    progress = Path(sys.argv[2]).with_suffix('.progress.log')
    if progress.exists():
        print(progress.read_text(encoding='utf-8'), flush=True)
sys.exit(result.returncode if result is not None else 1)
