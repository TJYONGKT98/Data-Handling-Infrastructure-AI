"""Mortgage arrears forecasting API.

Run locally:  uvicorn app.main:app --port 8000      (from the serving/ directory)
Docs:         http://127.0.0.1:8000/docs
"""
import hashlib
import json
import logging
import os
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request

from .model import ARCHITECTURE_ID, RidgeForecaster, audit
from .preprocessing import encode, next_quarter
from .schemas import BatchForecast, BatchRequest, Forecast, ForecastRequest

MODEL_DIR = Path(os.getenv("MODEL_DIR", Path(__file__).resolve().parent.parent / "model_bundle"))
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
log = logging.getLogger("arrears-api")
STATE: dict = {}


def load_bundle(model_dir: Path):
    """Loads and verifies the bundle. Any problem raises: the service refuses to start."""
    metadata = json.loads((model_dir / "metadata.json").read_text())
    raw = (model_dir / "model.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != metadata["artifact"]["model_sha256"]:
        raise RuntimeError("model.json does not match the checksum in metadata.json")
    params = json.loads(raw)
    if metadata["model"]["architecture"] != ARCHITECTURE_ID:
        raise RuntimeError(f"architecture {metadata['model']['architecture']} is not supported")
    report = audit(params)
    if not report["ok"]:
        raise RuntimeError(f"model failed the audit: {report['problems']}")
    return RidgeForecaster(params), metadata


@asynccontextmanager
async def lifespan(app: FastAPI):
    model, metadata = load_bundle(MODEL_DIR)                  # ONCE, not per request
    STATE.update(model=model, metadata=metadata)
    log.info("loaded %s v%s from %s", metadata["model_name"], metadata["model_version"], MODEL_DIR)
    yield
    STATE.clear()


app = FastAPI(title="Mortgage Arrears Forecasting API", version="1.0.0", lifespan=lifespan,
              description="Sprint 4: serves the Sprint 3 pooled ridge model (next-quarter arrears, PDH and BTL).")


@app.middleware("http")
async def add_timing(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    ms = (time.perf_counter() - start) * 1000
    response.headers["X-Process-Time-ms"] = f"{ms:.2f}"
    if "metadata" in STATE:
        response.headers["X-Model-Version"] = STATE["metadata"]["model_version"]
    log.info("%s %s -> %s in %.2f ms", request.method, request.url.path, response.status_code, ms)
    return response


def _forecast(reqs: list[ForecastRequest]) -> list[Forecast]:
    meta = STATE["metadata"]
    threshold = meta["model"]["early_warning_growth_threshold"]
    bodies = [r.model_dump() for r in reqs]
    try:
        X = encode(bodies)
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    growth = STATE["model"].predict_growth(X).tolist()
    out = []
    for b, g in zip(bodies, growth):
        current = b["arrears_history"][-1]
        out.append(Forecast(loan_format=b["loan_format"], quarter=b["quarter"], target_quarter=next_quarter(b["quarter"]),
                            current_arrears=current, predicted_growth=round(g, 6),
                            predicted_arrears=round(current * (1 + g), 1), rising_arrears_flag=g > threshold,
                            model_version=meta["model_version"]))
    return out


@app.get("/health")
def health():
    return {"status": "ok" if "model" in STATE else "loading", "model_loaded": "model" in STATE}


@app.get("/model")
def model_info():
    m = STATE["metadata"]
    return {k: m[k] for k in ("model_name", "model_version", "created_at", "model", "training", "evaluation",
                              "intended_use", "limitations")}


@app.post("/predict", response_model=Forecast)
def predict(req: ForecastRequest):
    return _forecast([req])[0]


@app.post("/predict/batch", response_model=BatchForecast)
def predict_batch(batch: BatchRequest):
    fc = _forecast(batch.requests)
    return BatchForecast(model_version=STATE["metadata"]["model_version"], count=len(fc), forecasts=fc)
