"""CLI for geo-geofence-engine."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import GeofenceEngine


def build_parser():
    p = argparse.ArgumentParser(
        prog="geo-geofence-engine", description="Track geofence enter/exit events."
    )
    p.add_argument(
        "fixes", nargs="?", default="-", type=Path, help="JSONL fixes {asset, lat, lon, ts}"
    )
    p.add_argument(
        "--fences", type=Path, required=True, help="JSON fences [{id,type,center,radius_m|ring}]"
    )
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        fences = json.loads(args.fences.read_text(encoding="utf-8"))
        if isinstance(fences, dict):
            fences = fences.get("fences", [])
        text = (
            sys.stdin.read() if str(args.fixes) == "-" else args.fixes.read_text(encoding="utf-8")
        )
        fixes = [json.loads(line) for line in text.splitlines() if line.strip()]
        events = GeofenceEngine(fences).process_stream(fixes)
        print(
            json.dumps(events, indent=2)
            if args.json
            else "\n".join(f"{e['event']} {e['asset']}@{e['fence']} ts={e['ts']}" for e in events)
            or "no events"
        )
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
