from __future__ import annotations

import random
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

from karnataka_dataset import generate_karnataka_records
from ml_model import build_hotspots, evaluate_model, load_crime_data, score_route


BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent
DATA_PATH = BASE_DIR / "data" / "karnataka_crime_sample.csv"

app = Flask(__name__, static_folder=str(ROOT_DIR / "frontend"), static_url_path="")
CORS(app)

crime_frame = load_crime_data(DATA_PATH) + generate_karnataka_records()
hotspots = build_hotspots(crime_frame, clusters=121)


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "records": len(crime_frame), "hotspots": len(hotspots)})


@app.get("/api/hotspots")
def get_hotspots():
    return jsonify([spot.__dict__ for spot in hotspots])


@app.get("/api/model-metrics")
def model_metrics():
    return jsonify(evaluate_model(crime_frame, hotspots))


@app.get("/api/live-crimes")
def live_crimes():
    source = random.sample(crime_frame, min(6, len(crime_frame)))
    events = []
    for index, row in enumerate(source):
        events.append(
            {
                "id": f"live-{index}-{random.randint(1000, 9999)}",
                "primaryType": row["primary_type"],
                "description": row["description"],
                "lat": round(float(row["latitude"]) + random.uniform(-0.003, 0.003), 6),
                "lng": round(float(row["longitude"]) + random.uniform(-0.003, 0.003), 6),
                "severity": int(row["weight"]),
            }
        )
    return jsonify(events)


@app.post("/api/score-route")
def route_score():
    payload = request.get_json(force=True)
    points = payload.get("points", [])
    return jsonify(score_route(points, hotspots))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
