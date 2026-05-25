import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import room_manager, storage


@pytest.fixture(autouse=True)
def clean_state():
    storage.clear()
    room_manager.clear()
    yield
    storage.clear()
    room_manager.clear()


@pytest.fixture
def client():
    return TestClient(app)


def auth_headers(user_id: int = 10, role: str = "user") -> dict[str, str]:
    return {"X-User-Id": str(user_id), "X-User-Role": role}
