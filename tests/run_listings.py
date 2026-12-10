"""Run every book listing and save its real output.

Each listing lives at chNN/listing_NN_MM.py. This script runs each one in a
fresh Python process from the repository root, captures what it prints, and
writes the result to chNN/output/listing_NN_MM.txt. The manuscript takes its
"Output" blocks from those files, so no output in the book is typed by hand.

A listing whose first five lines contain "# requires: X", where X is
credentials, network, docker or github, cannot run in a plain offline
environment. It is skipped here and tested by hand on a machine that has what
it needs; see tests/test_register.csv. The same four words appear in the
book's draft marks, [UNTESTED: REQUIRES X].

Usage:
    python tests/run_listings.py            # all chapters
    python tests/run_listings.py ch02 ch03  # selected chapters
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TIMEOUT_SECONDS = 600


REASONS = ("credentials", "network", "docker", "github")


def requirement(path: Path) -> str | None:
    """Return the reason a listing cannot run automatically, or None."""
    head = path.read_text(encoding="utf-8").splitlines()[:5]
    for line in head:
        text = line.strip().lower()
        if text.startswith("# requires:"):
            reason = text.split(":", 1)[1].strip()
            if reason in REASONS:
                return reason
    return None


def run_listing(path: Path) -> tuple[str, str]:
    """Run one listing and return (status, captured output)."""
    env = {**os.environ, "PYTHONHASHSEED": "0", "MPLBACKEND": "Agg"}
    try:
        result = subprocess.run(
            [sys.executable, str(path)],
            cwd=ROOT, env=env, capture_output=True, text=True,
            timeout=TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        return "TIMEOUT", ""
    output = result.stdout + result.stderr
    return ("PASS" if result.returncode == 0 else "FAIL"), output


def main(chapters: list[str]) -> int:
    """Run the listings for the given chapters and print a summary."""
    folders = [ROOT / c for c in chapters] if chapters else sorted(ROOT.glob("ch0[1-8]"))
    failures = 0
    for folder in folders:
        for listing in sorted(folder.glob("listing_*.py")):
            reason = requirement(listing)
            if reason:
                print(f"SKIP  {listing.relative_to(ROOT)}  (requires {reason})")
                continue
            status, output = run_listing(listing)
            out_file = folder / "output" / f"{listing.stem}.txt"
            out_file.parent.mkdir(exist_ok=True)
            out_file.write_text(output, encoding="utf-8")
            print(f"{status:5} {listing.relative_to(ROOT)}")
            failures += status != "PASS"
    print(f"\n{failures} listing(s) failed.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
