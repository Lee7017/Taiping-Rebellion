"""Run the complete browser regression suite, locally or in GitHub Actions."""
from pathlib import Path
import sys

if __name__ == "__main__":
    import pytest
    suite = Path(__file__).resolve().parent / "tests" / "ui"
    raise SystemExit(pytest.main([str(suite), "-n", "2", "--dist", "load",
                                 "--maxschedchunk=1", "--durations=20", "-rP",
                                 *sys.argv[1:]]))
