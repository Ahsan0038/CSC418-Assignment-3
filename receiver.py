"""Local Flask receiver for the CSC418 demonstration."""
import json
from datetime import datetime, timezone
from pathlib import Path
from flask import Flask, request, abort

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 2_000_000
base = Path(__file__).resolve().parent

@app.post("/report")
def receive():
    data = request.get_json()
    if not isinstance(data, dict) or data.get("overall_status") not in ("passed", "failed"):
        abort(400)
    tests = data.get("tests")
    if not isinstance(tests, list) or any(not isinstance(t, dict) or t.get("result") not in ("passed", "failed") for t in tests):
        abort(400)
    passed = sum(t["result"] == "passed" for t in tests)
    if (len(tests), passed, len(tests)-passed) != (data.get("total"), data.get("passed"), data.get("failed")):
        abort(400)
    history = base / "report-history"
    history.mkdir(exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    name = f"{stamp}-{data['overall_status']}.json"
    body = json.dumps(data, indent=2)
    (history / name).write_text(body, encoding="utf8")
    pending = base / "test-report.json.tmp"
    pending.write_text(body, encoding="utf8")
    pending.replace(base / "test-report.json")
    print("Received", name, flush=True)
    return {"saved": name}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, threaded=False, debug=False)
