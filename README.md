# geo-geofence-engine

High-speed geofence enter/exit/dwell state tracker for moving asset telemetry streams (circles and polygons). Built with Python for geospatial geometry, spatial indexing, and routing, it is designed to run locally and be exercised entirely offline in tests.

## Problem

Fleet telemetry needs enter/exit events with dwell times, not raw position dumps. This engine tracks per-asset fence state and emits transitions only.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Process a fix stream:

```bash
geo-geofence-engine fixes.jsonl --fences fences.json --json
```

3. Python API:

```bash
python3 -c "from geo_geofence_engine import GeofenceEngine; e=GeofenceEngine([{'id':'d','type':'circle','center':[0,0],'radius_m':100}]); print(e.process('a',0,0,0))"
```

## Architecture

Circle fences test haversine distance; polygons use ray casting on (lon, lat) rings. State per asset×fence emits enter on false→true and exit (with dwell seconds) on true→false; current dwell is queryable live.

## Usage

```python
from geo_geofence_engine import GeofenceEngine

engine = GeofenceEngine(fences)
events = engine.process_stream(fixes)
print(events)
```

CLI flags: positional `fixes` (or `-`), required `--fences PATH`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
