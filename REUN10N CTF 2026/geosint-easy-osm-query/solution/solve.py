#!/usr/bin/env python3
"""Solution for geosint-easy-osm-query ("Extract").

The brief asks about a structure described by its map attributes, not by a
picture, so no recognition is needed: open the extract, filter by tag, and
compute the centre of its footprint.

Two things worth noticing:

  * Overpass returns ways with a `bounds` for convenience, but the bounds are
    the bounding box of the geometry — the centre of the box is the standard
    way to name "the location of" a building;
  * the flag wants 4 decimals, which is about 11 m, so rounding is part of the
    answer format rather than a loss of precision.

Usage:  python3 solution/solve.py [--osm dist/area.osm.json]
"""
import argparse, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FLAG_RE = re.compile(r"rectf26\{[^}]+\}")


def centroid(element):
    b = element.get("bounds")
    if b:
        return (b["minlat"] + b["maxlat"]) / 2, (b["minlon"] + b["maxlon"]) / 2
    geom = element["geometry"]
    return (sum(p["lat"] for p in geom) / len(geom),
            sum(p["lon"] for p in geom) / len(geom))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--osm", default=str(ROOT / "dist" / "area.osm.json"))
    a = ap.parse_args()
    data = json.loads(pathlib.Path(a.osm).read_text())
    els = data["elements"]
    named = [e for e in els if "name" in e.get("tags", {})]
    print(f"[*] {len(els)} elements, {len(named)} named")

    towers = [e for e in els
              if e.get("tags", {}).get("building") == "tower"
              and e.get("tags", {}).get("tourism") == "attraction"]
    if len(towers) != 1:
        print(f"[-] expected one match, got {len(towers)}")
        return 1
    e = towers[0]
    node_count = len(e.get("nodes", []))
    lat, lon = centroid(e)
    print(f"[*] way {e['id']} ({e['tags']['name']}): {node_count} nodes, "
          f"centroid {lat:.5f}, {lon:.5f}")
    flag = f"rectf26{{{lat:.4f}_N_{lon:.4f}_E}}"
    print(flag); print(flag)
    return 0


if __name__ == "__main__":
    sys.exit(main())
