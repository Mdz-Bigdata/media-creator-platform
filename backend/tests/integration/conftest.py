from pathlib import Path
import sys

import pytest
from fastapi.testclient import TestClient

BACKEND_ROOT = Path(__file__).resolve().parents[2]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from main import app


@pytest.fixture
def ws_client():
    with TestClient(app).websocket_connect('/api/v1/ws/') as websocket:
        yield websocket


@pytest.fixture
def external_client():
    return TestClient(app)


@pytest.fixture
def sample_video_file(tmp_path: Path):
    sample = tmp_path / 'sample.mp4'
    sample.write_bytes(b'fake-video')
    return sample


def pytest_collection_modifyitems(config, items):
    has_external_env = config.getoption('-m', default='') == 'external' or bool(
        __import__('os').environ.get('PHASE1_EXTERNAL_TESTS')
    )

    if has_external_env:
        return

    skip_external = pytest.mark.skip(reason='external tests require PHASE1_EXTERNAL_TESTS=1')
    for item in items:
        if 'external' in item.keywords:
            item.add_marker(skip_external)
