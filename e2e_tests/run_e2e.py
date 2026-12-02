"""Ain El Minya E2E Test Suite Runner.

Executes the complete 4-tier requirement-driven E2E test suite
and outputs aggregate metrics across all tiers.
"""
from __future__ import annotations

import sys
from pathlib import Path
import pytest

if __name__ == "__main__":
    workspace_root = Path(__file__).resolve().parent.parent
    test_dir = workspace_root / "e2e_tests"

    args = [
        str(test_dir),
        "-v",
        "-c",
        str(test_dir / "pytest.ini"),
    ] + sys.argv[1:]

    print("=" * 70)
    print("AIN EL MINYA — 4-TIER REQUIREMENT-DRIVEN E2E TEST SUITE")
    print(f"Target Directory: {test_dir}")
    print("=" * 70)

    exit_code = pytest.main(args)
    sys.exit(exit_code)
