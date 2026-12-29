import json
import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

HERE = Path(__file__).parent
os.environ.setdefault("MODEL_DIR", str(HERE.parent / "model_bundle"))
from app.main import app  # noqa: E402

CASES = json.loads((HERE / "fixtures" / "parity.json").read_text())
VALID = CASES[0]["request"]


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def test_health(client):
    assert client.get("/health").json() == {"status": "ok", "model_loaded": True}


def test_model_info_has_provenance(client):
    info = client.get("/model").json()
    assert info["training"]["data_versions"] and info["evaluation"]["test_fingerprint"]


def test_parity_with_notebook(client):
    for case in CASES:
        got = client.post("/predict", json=case["request"]).json()["predicted_growth"]
        assert abs(got - case["expected_growth"]) < 1e-6


def test_level_is_current_times_one_plus_growth(client):
    r = client.post("/predict", json=VALID).json()
    assert abs(r["predicted_arrears"] - r["current_arrears"] * (1 + r["predicted_growth"])) < 0.1


def test_batch_matches_single(client):
    single = [client.post("/predict", json=c["request"]).json()["predicted_growth"] for c in CASES[:5]]
    batch = client.post("/predict/batch", json={"requests": [c["request"] for c in CASES[:5]]}).json()
    assert [f["predicted_growth"] for f in batch["forecasts"]] == single


@pytest.mark.parametrize("change", [
    {"loan_format": "COMMERCIAL"}, {"over180_share": 1.4}, {"quarter": "2024-09"},
    {"arrears_history": [1, 2, 3, 4]}, {"arrears_history": [0, 1, 2, 3, 4]}, {"unexpected": 1},
])
def test_invalid_input_rejected(client, change):
    assert client.post("/predict", json={**VALID, **change}).status_code == 422
