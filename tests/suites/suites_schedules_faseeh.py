import sys
from pathlib import Path

import pytest


if __name__ == "__main__":
    tests_dir = Path(__file__).resolve().parents[1]
    pytest_args = [
        "-c",
        str(tests_dir.parent / "pytest.ini"),
        str(tests_dir / "pytest" / "test_schedules_faseeh.py"),
        str(tests_dir / "selenium" / "test_selenuim_schedules_faseeh.py"),
    ]
    raise SystemExit(pytest.main([*pytest_args, *sys.argv[1:]]))