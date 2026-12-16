import json

from geo_geofence_engine import GeofenceEngine
from geo_geofence_engine.cli import main

FENCES = [
    {"id": "depot", "type": "circle", "center": [48.85, 2.35], "radius_m": 1000},
    {
        "id": "zone",
        "type": "polygon",
        "ring": [[2.30, 48.80], [2.40, 48.80], [2.40, 48.90], [2.30, 48.90]],
    },
]
FIXES = [
    {"asset": "van-1", "lat": 48.85, "lon": 2.35, "ts": 0},
    {"asset": "van-1", "lat": 48.86, "lon": 2.36, "ts": 60},
    {"asset": "van-1", "lat": 49.50, "lon": 3.50, "ts": 600},
]


def test_circle_and_polygon_events():
    engine = GeofenceEngine(FENCES)
    events = engine.process_stream(FIXES)
    kinds = [(e["event"], e["fence"]) for e in events]
    assert ("enter", "depot") in kinds
    assert ("enter", "zone") in kinds
    exits = [e for e in events if e["event"] == "exit"]
    assert exits and any(e["dwell_seconds"] == 600 for e in exits)
    assert engine.is_inside("van-1", "depot") is False


def test_cli(tmp_path, capsys):
    fences = tmp_path / "fences.json"
    fixes = tmp_path / "fixes.jsonl"
    fences.write_text(json.dumps(FENCES))
    fixes.write_text("\n".join(json.dumps(f) for f in FIXES))
    assert main([str(fixes), "--fences", str(fences), "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert any(e["event"] == "enter" for e in payload)
