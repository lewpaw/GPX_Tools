#!/usr/bin/env python3
"""Filter GPX files that have at least one point within given radius.

Usage example:
  python gpx_near_me.py --in C:/GPX --lat 50.0 --lon 14.0 --distance 100 --out C:/GPX/near_me
"""
from __future__ import annotations

import argparse
import math
import shutil
from pathlib import Path
from typing import Iterable

try:
    import gpxpy
except Exception:
    raise SystemExit("Missing dependency 'gpxpy'. Install with: pip install gpxpy")


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    R = 6371.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


def iter_gpx_files(input_dir: Path, recursive: bool = False) -> Iterable[Path]:
    if recursive:
        for p in input_dir.rglob("*.gpx"):
            if p.is_file():
                yield p
    else:
        for p in input_dir.iterdir():
            if p.is_file() and p.suffix.lower() == ".gpx":
                yield p


def gpx_has_point_within(gpx_path: Path, lat: float, lon: float, max_km: float) -> bool:
    try:
        with gpx_path.open("r", encoding="utf-8") as fh:
            gpx = gpxpy.parse(fh)
    except Exception:
        return False

    for w in getattr(gpx, "waypoints", []) or []:
        if haversine_km(lat, lon, w.latitude, w.longitude) <= max_km:
            return True

    for route in getattr(gpx, "routes", []) or []:
        for p in getattr(route, "points", []) or []:
            if haversine_km(lat, lon, p.latitude, p.longitude) <= max_km:
                return True

    for track in getattr(gpx, "tracks", []) or []:
        for segment in getattr(track, "segments", []) or []:
            for p in getattr(segment, "points", []) or []:
                if haversine_km(lat, lon, p.latitude, p.longitude) <= max_km:
                    return True

    return False


def make_unique_dst(dst_dir: Path, name: str) -> Path:
    dst = dst_dir / name
    if not dst.exists():
        return dst
    stem = dst.stem
    suffix = dst.suffix
    i = 1
    while True:
        candidate = dst_dir / f"{stem}-{i}{suffix}"
        if not candidate.exists():
            return candidate
        i += 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Filter GPX files by proximity to given coordinates")
    parser.add_argument("--in", dest="input_dir", required=True, help="Input folder with GPX files")
    parser.add_argument("--out", dest="output_dir", required=True, help="Output folder for matched GPX files")
    parser.add_argument("--lat", type=float, required=True, help="Latitude of center point")
    parser.add_argument("--lon", type=float, required=True, help="Longitude of center point")
    parser.add_argument("--distance", type=float, required=True, help="Distance in kilometers")
    parser.add_argument("--recursive", action="store_true", help="Search input directory recursively")

    args = parser.parse_args()
    in_dir = Path(args.input_dir)
    out_dir = Path(args.output_dir)

    if not in_dir.exists() or not in_dir.is_dir():
        print(f"Input directory does not exist: {in_dir}")
        return 2

    out_dir.mkdir(parents=True, exist_ok=True)

    files = list(iter_gpx_files(in_dir, recursive=args.recursive))
    if not files:
        print("No GPX files found in input directory.")
        return 0

    matched = 0
    for fp in files:
        try:
            ok = gpx_has_point_within(fp, args.lat, args.lon, args.distance)
        except Exception:
            ok = False
        if ok:
            dst = make_unique_dst(out_dir, fp.name)
            shutil.copy2(fp, dst)
            matched += 1
            print(f"Copied: {fp} -> {dst}")

    print(f"Done. Matched {matched} file(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
