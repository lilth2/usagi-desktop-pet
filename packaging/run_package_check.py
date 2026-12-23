"""Bound the native packaged smoke test and retain diagnostics on CI failure."""
import subprocess
import sys
from pathlib import Path

try:
    executable = Path(sys.argv[1]).resolve()
    output = Path(sys.argv[2]).resolve()
    if sys.platform == 'darwin':
        # LaunchServices registers/activates the bundle like Finder does. Direct
        # execution bypasses that lifecycle on newer macOS CI desktops.
        command = ['open', '-n', '-W', str(executable.parents[2]),
                   '--args', '--package-check', str(output)]
    else:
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
