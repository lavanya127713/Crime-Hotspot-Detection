from __future__ import annotations

import csv
from dataclasses import dataclass
from math import asin, cos, radians, sin, sqrt
from pathlib import Path
from typing import Iterable


RISK_WEIGHTS = {
    "HOMICIDE": 5,
    "ROBBERY": 4,
    "ASSAULT": 4,
    "BATTERY": 3,
    "BURGLARY": 3,
    "MOTOR VEHICLE THEFT": 3,
    "NARCOTICS": 2,
    "CRIMINAL DAMAGE": 2,
    "THEFT": 2,
    "CRIMINAL TRESPASS": 1,
}


@dataclass
class Hotspot:
    id: int
    lat: float
    lng: float
    incidents: int
    risk_score: float
    level: str
    color: str
    top_crime: str
    district: str
    taluk: str
    details: list[dict]


def load_crime_data(csv_path: Path) -> list[dict]:
    records = []
    with csv_path.open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            if not row.get("latitude") or not row.get("longitude"):
                continue
            primary_type = row.get("primary_type", "UNKNOWN").upper()
            records.append(
                {
                    "date": row.get("date", ""),
                    "primary_type": primary_type,
                    "description": row.get("description", ""),
                    "district": row.get("district", "Unknown"),
                    "taluk": row.get("taluk", "Unknown"),
                    "latitude": float(row["latitude"]),
                    "longitude": float(row["longitude"]),
                    "weight": RISK_WEIGHTS.get(primary_type, 1),
                }
            )
    return records


def build_hotspots(records: list[dict], clusters: int = 8) -> list[Hotspot]:
    if not records:
        return []

    clusters = max(1, min(clusters, len(records)))
    labels = _cluster_labels(records, clusters)
    grouped_records: dict[int, list[dict]] = {}
    for record, label in zip(records, labels):
        grouped_records.setdefault(label, []).append(record)

    grouped = []
    for cluster_id, group in grouped_records.items():
        incidents = len(group)
        total_weight = sum(record["weight"] for record in group)
        risk_score = round(float(total_weight * (1 + incidents / 10)), 2)
        level, color = _risk_level(risk_score)
        top_crime = _most_common(record["primary_type"] for record in group)
        district = _most_common(record.get("district", "Unknown") for record in group)
        taluk = _most_common(record.get("taluk", "Unknown") for record in group)
        grouped.append(
            Hotspot(
                id=int(cluster_id),
                lat=round(sum(record["latitude"] for record in group) / incidents, 6),
                lng=round(sum(record["longitude"] for record in group) / incidents, 6),
                incidents=incidents,
                risk_score=risk_score,
                level=level,
                color=color,
                top_crime=top_crime,
                district=district,
                taluk=taluk,
                details=_crime_details(group),
            )
        )

    return sorted(grouped, key=lambda item: item.risk_score, reverse=True)


def score_route(points: Iterable[dict], hotspots: list[Hotspot]) -> dict:
    total_risk = 0.0
    red_hits = 0
    yellow_hits = 0

    for point in points:
        lat = float(point["lat"])
        lng = float(point["lng"])
        for spot in hotspots:
            distance = haversine_km(lat, lng, spot.lat, spot.lng)
            if distance <= 0.55:
                multiplier = max(0.1, 1 - distance / 0.55)
                total_risk += spot.risk_score * multiplier
                red_hits += 1 if spot.level == "High" else 0
                yellow_hits += 1 if spot.level == "Medium" else 0

    safety_score = round(max(0, 100 - total_risk), 2)
    return {
        "risk": round(total_risk, 2),
        "safetyScore": safety_score,
        "redHotspotHits": red_hits,
        "yellowHotspotHits": yellow_hits,
    }


def evaluate_model(records: list[dict], hotspots: list[Hotspot]) -> dict:
    if not records or not hotspots:
        return {"records": 0, "hotspots": 0, "estimatedAccuracy": 0}

    correct = 0
    for record in records:
        nearest = min(
            hotspots,
            key=lambda spot: haversine_km(record["latitude"], record["longitude"], spot.lat, spot.lng),
        )
        expected = _expected_level(record.get("weight", 1))
        if nearest.level == expected or (expected == "Medium" and nearest.level == "High"):
            correct += 1

    return {
        "records": len(records),
        "hotspots": len(hotspots),
        "estimatedAccuracy": round((correct / len(records)) * 100, 2),
    }


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    earth_radius = 6371
    d_lat = radians(lat2 - lat1)
    d_lng = radians(lng2 - lng1)
    a = sin(d_lat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(d_lng / 2) ** 2
    return 2 * earth_radius * asin(sqrt(a))


def _cluster_labels(records: list[dict], clusters: int) -> list[int]:
    lat_min = min(record["latitude"] for record in records)
    lat_max = max(record["latitude"] for record in records)
    lng_min = min(record["longitude"] for record in records)
    lng_max = max(record["longitude"] for record in records)
    grid_size = max(1, round(sqrt(clusters)))
    seen: dict[tuple[int, int], int] = {}
    labels = []

    for record in records:
        lat_span = lat_max - lat_min or 1
        lng_span = lng_max - lng_min or 1
        lat_bucket = min(grid_size - 1, int(((record["latitude"] - lat_min) / lat_span) * grid_size))
        lng_bucket = min(grid_size - 1, int(((record["longitude"] - lng_min) / lng_span) * grid_size))
        bucket = (lat_bucket, lng_bucket)
        if bucket not in seen:
            seen[bucket] = len(seen)
        labels.append(seen[bucket])

    return labels


def _most_common(values: Iterable[str]) -> str:
    counts: dict[str, int] = {}
    for value in values:
        counts[value] = counts.get(value, 0) + 1
    return max(counts, key=counts.get)


def _crime_details(records: list[dict]) -> list[dict]:
    ordered = sorted(records, key=lambda record: record.get("weight", 1), reverse=True)
    return [
        {
            "date": record.get("date", ""),
            "crime": record.get("primary_type", "UNKNOWN"),
            "description": record.get("description", ""),
            "district": record.get("district", "Unknown"),
            "taluk": record.get("taluk", "Unknown"),
            "lat": record.get("latitude"),
            "lng": record.get("longitude"),
        }
        for record in ordered[:6]
    ]


def _risk_level(score: float) -> tuple[str, str]:
    if score >= 70:
        return "High", "red"
    if score >= 35:
        return "Medium", "yellow"
    return "Low", "green"


def _expected_level(weight: int | float) -> str:
    if weight >= 4:
        return "High"
    if weight >= 2:
        return "Medium"
    return "Low"
