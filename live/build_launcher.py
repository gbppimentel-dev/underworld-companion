"""Build the stdout capture launcher with Zig (no game binaries required)."""
import os
from pathlib import Path
import shutil
import subprocess
import sys

base = Path(__file__).resolve().parent
zig = sys.argv[1] if len(sys.argv) > 1 else shutil.which('zig')
if not zig:
    raise SystemExit('Usage: python3 build_launcher.py /path/to/zig')
subprocess.run([zig, 'cc', '-target', 'x86_64-windows-gnu', '-O2', '-s',
                str(base / 'launcher.c'), '-o', str(base / 'HadesLauncher.exe')], check=True)
print(base / 'HadesLauncher.exe')
