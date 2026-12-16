"""Run each test module in an isolated Python process, without any live model."""
from pathlib import Path
import subprocess,sys
root=Path(__file__).resolve().parents[1]
for directory in ('handoff','native','meter','tests'):
    for test in sorted((root/directory).glob('test_*.py')):
        print(test.relative_to(root),flush=True)
        subprocess.run([sys.executable,'-I','-B',str(test)],cwd=root,check=True)
