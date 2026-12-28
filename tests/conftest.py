import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture()
def kumark(tmp_path):
    from station import config, db
    db.close()
    config.reset_for_tests(tmp_path / "data")
    config.ensure_dirs()
    config.update_settings({"ai_provider": "demo"})
    yield config
    db.close()


def wait_for(sid, timeout=120):
    from station import submissions
    t0 = time.time()
    while time.time() - t0 < timeout:
        s = submissions.get(sid)
        if s["status"] not in ("queued", "grading") and not submissions.busy(sid):
            return s
        time.sleep(0.15)
    raise AssertionError("grading timed out")
