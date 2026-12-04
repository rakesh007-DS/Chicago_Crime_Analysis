"""Download the reference data used by the dashboard. Run once; the outputs are committed.

    python -m dashboard.build_reference_data

- data/chicago_weather.csv: Chi's Open-Meteo request, restricted to the frozen crime dates.
- dashboard/assets/geo/*.geojson: official City of Chicago boundaries, simplified for the browser.
"""
import json
from pathlib import Path

import numpy as np
import requests

from dashboard.weather import get_chicago_weather

ROOT = Path(__file__).resolve().parents[1]
GEO_DIR = ROOT / "dashboard" / "assets" / "geo"
SOURCES = {
    # Chicago Data Portal: "Boundaries - City" and "Boundaries - Wards (2023-)"
    "chicago-boundary": ("https://data.cityofchicago.org/resource/qqq8-j68g.geojson", 0.00025),
    "wards": ("https://data.cityofchicago.org/resource/p293-wvbd.geojson?$limit=100", 0.00012),
}


# Role: simplify a polyline with the Ramer-Douglas-Peucker algorithm
# Input: (n, 2) coordinate array, tolerance in degrees
# Output: simplified coordinate array (first and last points kept)
def simplify_ring(points, tolerance):
    keep = np.zeros(len(points), dtype=bool)
    keep[[0, -1]] = True
    stack = [(0, len(points) - 1)]
    while stack:
        start, end = stack.pop()
        if end <= start + 1:
            continue
        a, b = points[start], points[end]
        segment = b - a
        norm = np.hypot(*segment)
        inner = points[start + 1:end]
        if norm == 0:
            dist = np.hypot(*(inner - a).T)
        else:
            dist = np.abs(segment[0] * (inner[:, 1] - a[1]) - segment[1] * (inner[:, 0] - a[0])) / norm
        i = int(np.argmax(dist))
        if dist[i] > tolerance:
            mid = start + 1 + i
            keep[mid] = True
            stack += [(start, mid), (mid, end)]
    return points[keep]


# Role: download one boundary layer and write a light GeoJSON
# Input: layer name, source URL, simplification tolerance
# Output: path of the written file
def build_boundary(name, url, tolerance):
    source = requests.get(url, timeout=120).json()
    features = []
    for feature in source["features"]:
        geometry = feature["geometry"]
        polygons = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]
        simplified = []
        for polygon in polygons:
            rings = [simplify_ring(np.asarray(ring, dtype=float), tolerance) for ring in polygon]
            rings = [np.round(r, 5).tolist() for r in rings if len(r) >= 4]
            if rings:
                simplified.append(rings)
        props = {"ward": int(feature["properties"]["ward"])} if name == "wards" else {"name": "Chicago"}
        features.append({"type": "Feature", "properties": props,
                         "geometry": {"type": "MultiPolygon", "coordinates": simplified}})
    path = GEO_DIR / f"{name}.geojson"
    path.write_text(json.dumps({"type": "FeatureCollection", "features": features}, separators=(",", ":")))
    return path


if __name__ == "__main__":
    GEO_DIR.mkdir(parents=True, exist_ok=True)
    for layer, (address, tol) in SOURCES.items():
        out = build_boundary(layer, address, tol)
        print(f"{out.relative_to(ROOT)}: {out.stat().st_size / 1024:.0f} KB")
    # Same request as Chi's notebook, limited to the frozen dataset coverage.
    weather = get_chicago_weather("2025-11-26", "2026-11-25")
    print(f"data/chicago_weather.csv: {len(weather)} days")
