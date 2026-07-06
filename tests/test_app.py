import importlib.util
import os

import pytest
import requests


# Load app.py by path to avoid import path issues
HERE = os.path.dirname(os.path.dirname(__file__))
APP_PATH = os.path.join(HERE, "app.py")
spec = importlib.util.spec_from_file_location("app_module", APP_PATH)
app_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app_module)
app = app_module.app


@pytest.fixture(autouse=True)
def reset_state():
    # Clear in-memory inventory and reset next_id before each test
    app_module.inventory.clear()
    app_module.next_id = 1
    yield


@pytest.fixture
def client():
    app.testing = True
    with app.test_client() as client:
        yield client


class DummyResp:
    def __init__(self, status_code=200, data=None, raise_on_json=False):
        self.status_code = status_code
        self._data = data
        self._raise = raise_on_json

    def json(self):
        if self._raise:
            raise ValueError("invalid json")
        return self._data


def test_inventory_crud(client):
    # initially empty
    r = client.get("/inventory")
    assert r.status_code == 200 and r.get_json() == []

    # create
    r = client.post(
        "/inventory", json={"name": "Milk", "price": 2.5, "stock": 5})
    assert r.status_code == 201
    created = r.get_json()["item"]
    assert created["id"] == 1

    # read
    r = client.get("/inventory/1")
    assert r.status_code == 200 and r.get_json()["name"] == "Milk"

    # update
    r = client.patch("/inventory/1", json={"price": 3.0})
    assert r.status_code == 200 and r.get_json()["item"]["price"] == 3.0

    # delete
    r = client.delete("/inventory/1")
    assert r.status_code == 200
    r = client.get("/inventory/1")
    assert r.status_code == 404


def test_lookup_success(monkeypatch, client):
    fake = {"status": 1, "product": {"code": "999",
                                     "product_name": "TestProd", "brands": "B", "categories": "C"}}
    monkeypatch.setattr(requests, "get", lambda *a, **k: DummyResp(200, fake))

    r = client.get("/lookup/999")
    assert r.status_code == 200
    body = r.get_json()
    assert body["barcode"] == "999"


def test_lookup_not_found(monkeypatch, client):
    fake = {"status": 0}
    monkeypatch.setattr(requests, "get", lambda *a, **k: DummyResp(200, fake))
    r = client.get("/lookup/000")
    assert r.status_code == 404


def test_lookup_forbidden(monkeypatch, client):
    monkeypatch.setattr(requests, "get", lambda *a, **k: DummyResp(403, None))
    r = client.get("/lookup/forbidden")
    assert r.status_code == 403
