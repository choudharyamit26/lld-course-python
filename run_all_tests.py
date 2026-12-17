"""
Run every test suite in this series.

    python run_all_tests.py

Each chapter/problem folder is self-contained (several reuse the package
name `gameengine`), so each suite runs in its own Python process from its
own folder.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

SUITES = sorted(p for p in (ROOT / "part1_game_engine").glob("ch*") if p.is_dir()) + \
         sorted(p for p in (ROOT / "part2_machine_coding").glob("0*") if p.is_dir()) + \
         sorted(p for p in (ROOT / "part3_live_classes").glob("0*") if p.is_dir())


def main() -> int:
    failures = []
    for suite in SUITES:
        result = subprocess.run([sys.executable, "-m", "unittest", "-q"], cwd=suite,
                                capture_output=True, text=True)
        summary = [l for l in result.stderr.splitlines() if l.startswith(("Ran", "OK", "FAILED"))]
        status = "PASS" if result.returncode == 0 else "FAIL"
        print(f"{status}  {suite.relative_to(ROOT)}  {' '.join(summary)}")
        if result.returncode != 0:
            failures.append(suite)
            print(result.stderr)
    print(f"\n{len(SUITES) - len(failures)}/{len(SUITES)} suites passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
