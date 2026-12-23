import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture()
def station(tmp_path):
    from station import config, db, pipeline
    db.close()
    config.reset_for_tests(tmp_path / "data")
    config.ensure_dirs()
    config.update_settings({"device_mode": "simulated", "ai_provider": "simulated", "demo_mode": False})
    pipeline.clear_cache()
    yield config
    db.close()
