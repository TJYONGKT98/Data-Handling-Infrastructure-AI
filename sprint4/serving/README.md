# Mortgage arrears forecasting API

Serves the Sprint 3 pooled ridge model: next-quarter accounts in arrears for PDH and BTL.

```bash
pip install -r requirements-dev.txt
uvicorn app.main:app --port 8000          # docs at http://127.0.0.1:8000/docs
pytest -q tests                           # contract, parity and validation tests
docker build -t arrears-api . && docker run -p 8080:8080 -e WEB_CONCURRENCY=2 arrears-api
```

`model_bundle/` holds `model.json`, `metadata.json` (with the SHA-256 of model.json) and a model card. The service refuses to
start if the checksum or the audit fails. Swap models by pointing `MODEL_DIR` at another bundle.
