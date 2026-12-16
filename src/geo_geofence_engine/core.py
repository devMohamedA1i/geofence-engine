"""Geofence enter/exit/dwell tracking for moving asset telemetry."""

from __future__ import annotations

import math


def _haversine_m(lat1, lon1, lat2, lon2):
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    )
    return 2 * 6371008.8 * math.asin(min(1.0, math.sqrt(a)))


def _point_in_polygon(point, ring):
    px, py = float(point[0]), float(point[1])
    inside = False
    points = [(float(x), float(y)) for x, y in ring]
    if len(points) > 1 and points[0] == points[-1]:
        points = points[:-1]
    for i, (x1, y1) in enumerate(points):
        x2, y2 = points[(i + 1) % len(points)]
        if (y1 > py) != (y2 > py):
            x_cross = x1 + (py - y1) * (x2 - x1) / (y2 - y1)
            if px < x_cross:
                inside = not inside
    return inside


class GeofenceEngine:
    def __init__(self, fences):
        """fences: [{id, type: 'circle'|'polygon', center/radius_m or ring}]"""
        self.fences = {str(f["id"]): dict(f) for f in fences or []}
        self._inside = {}
        self._since = {}

    def _is_inside(self, fence, lat, lon):
        if fence.get("type") == "circle":
            center = fence.get("center") or fence.get("centre")
            return _haversine_m(lat, lon, center[0], center[1]) <= float(
                fence.get("radius_m", fence.get("radius", 0))
            )
        return _point_in_polygon((lon, lat), fence.get("ring", []))

    def process(self, asset_id, lat, lon, ts):
        asset_id = str(asset_id)
        events = []
        current = self._inside.setdefault(asset_id, {})
        for fence_id, fence in self.fences.items():
            inside_now = self._is_inside(fence, float(lat), float(lon))
            was_inside = current.get(fence_id, False)
            if inside_now and not was_inside:
                current[fence_id] = True
                self._since[(asset_id, fence_id)] = ts
                events.append(
                    {
                        "event": "enter",
                        "asset": asset_id,
                        "fence": fence_id,
                        "ts": ts,
                        "lat": float(lat),
                        "lon": float(lon),
                    }
                )
            elif not inside_now and was_inside:
                current[fence_id] = False
                since = self._since.pop((asset_id, fence_id), ts)
                events.append(
                    {
                        "event": "exit",
                        "asset": asset_id,
                        "fence": fence_id,
                        "ts": ts,
                        "dwell_seconds": float(ts) - float(since),
                        "lat": float(lat),
                        "lon": float(lon),
                    }
                )
        return events

    def process_stream(self, fixes):
        events = []
        for fix in fixes or []:
            events.extend(self.process(fix["asset"], fix["lat"], fix["lon"], fix["ts"]))
        return events

    def is_inside(self, asset_id, fence_id):
        return self._inside.get(str(asset_id), {}).get(str(fence_id), False)

    def dwell_seconds(self, asset_id, fence_id, now):
        since = self._since.get((str(asset_id), str(fence_id)))
        return float(now) - float(since) if since is not None else 0.0
