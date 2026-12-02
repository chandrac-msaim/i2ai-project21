"""The public entry point must preserve API auth, errors and static-asset failures."""
import pytest
from fastapi.testclient import TestClient

from app.public_demo import create_public_demo


@pytest.fixture
def demo(tmp_path):
    (tmp_path / "index.html").write_text("<!doctype html><title>synthetic-demo</title>")
    return TestClient(create_public_demo(tmp_path))


def test_react_routes_can_be_opened_directly(demo):
    for route in ("/", "/login", "/advisor", "/schedule/S27"):
        response = demo.get(route)
        assert response.status_code == 200
        assert "synthetic-demo" in response.text


def test_missing_assets_do_not_become_html_successes(demo):
    for route in ("/assets/missing.js", "/assets/no-extension", "/missing.css"):
        assert demo.get(route).status_code == 404


def test_api_errors_remain_json_and_are_not_cached(demo):
    response = demo.get("/api/does-not-exist")
    assert response.status_code == 404
    assert response.headers["content-type"].startswith("application/json")
    assert response.headers["cache-control"] == "no-store"
    assert "synthetic-demo" not in response.text


def test_mount_preserves_authentication(demo):
    response = demo.get("/api/auth/me")
    assert response.status_code == 401
    assert response.headers["x-content-type-options"] == "nosniff"


def test_missing_frontend_build_fails_explicitly(tmp_path):
    with pytest.raises(RuntimeError, match="Build the frontend first"):
        create_public_demo(tmp_path)
