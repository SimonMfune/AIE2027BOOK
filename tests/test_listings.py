"""Pytest entry point: every listing must run without error."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from run_listings import ROOT, requirement, run_listing  # noqa: E402

LISTINGS = sorted(ROOT.glob("ch0[1-8]/listing_*.py"))


@pytest.mark.parametrize("listing", LISTINGS, ids=lambda p: p.stem)
def test_listing_runs(listing: Path) -> None:
    """Run one listing and fail if it exits with an error."""
    reason = requirement(listing)
    if reason:
        pytest.skip(f"requires {reason}; tested by hand")
    status, output = run_listing(listing)
    assert status == "PASS", output
