"""Draws public/images/world/around.webp: the lands round the subcontinent, coarser than relief.webp but coded the same.

Heights are Terrain Tiles (github.com/tilezen/joerd, credited on /about/), zoom 5, columns 19-26 and rows 10-16, saved as
<x>-<y>.png from s3.amazonaws.com/elevation-tiles-prod/terrarium/5/<x>/<y>.png. Shores are
Natural Earth's (public domain): ne_10m_admin_0_countries_ind.geojson from github.com/nvkelso/natural-earth-vector. Then:

    uv run --with numpy,scipy,pillow scripts/make-around.py <folder of tiles> <file.geojson>
"""

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

# As AROUND in lib/geo.ts.
LON0, LON1, LAT0, LAT1 = 38, 122, -10, 55
PER_DEGREE = 15
WIDE, HIGH = (LON1 - LON0) * PER_DEGREE, (LAT1 - LAT0) * PER_DEGREE
FINE = 3
COLUMN, ROW, ZOOM, TILE = 19, 10, 5, 256
# How relief.webp codes height (metres to white) and the distance to the shore (per degree).
TOP = 6400
SHORE = 0.265
OUT = Path(__file__).parent.parent / "public/images/world/around.webp"


def main(tiles: str, countries: str) -> None:
    metres = np.zeros((7 * TILE, 8 * TILE), np.float32)
    for x in range(8):
        for y in range(7):
            r, g, b = np.moveaxis(np.asarray(Image.open(Path(tiles) / f"{COLUMN + x}-{ROW + y}.png").convert("RGB"), np.float32), 2, 0)
            metres[y * TILE : (y + 1) * TILE, x * TILE : (x + 1) * TILE] = r * 256 + g + b / 256 - 32768

    lon, lat = np.meshgrid(LON0 + (np.arange(WIDE) + 0.5) / PER_DEGREE, LAT1 - (np.arange(HIGH) + 0.5) / PER_DEGREE)
    whole = 2**ZOOM * TILE
    phi = np.radians(lat)
    across = (lon + 180) / 360 * whole - COLUMN * TILE - 0.5
    down = (1 - np.log(np.tan(phi) + 1 / np.cos(phi)) / math.pi) / 2 * whole - ROW * TILE - 0.5
    height = ndimage.map_coordinates(ndimage.gaussian_filter(metres, 0.6), [down, across], order=1, mode="nearest")

    size = (WIDE * FINE, HIGH * FINE)
    lands = Image.new("L", size, 0)
    pen = ImageDraw.Draw(lands)
    for country in json.loads(Path(countries).read_text())["features"]:
        shape = country["geometry"]
        for part in shape["coordinates"] if shape["type"] == "MultiPolygon" else [shape["coordinates"]]:
            for i, ring in enumerate(part):
                pen.polygon([((p[0] - LON0) * PER_DEGREE * FINE, (LAT1 - p[1]) * PER_DEGREE * FINE) for p in ring], fill=0 if i else 255)
    land = np.asarray(lands) > 0
    away = (ndimage.distance_transform_edt(land) - ndimage.distance_transform_edt(~land)) / (PER_DEGREE * FINE)
    shore = np.asarray(Image.fromarray((0.5 + away * SHORE).clip(0, 1).astype(np.float32)).resize((WIDE, HIGH), Image.Resampling.BOX))

    picture = np.zeros((HIGH, WIDE, 3), np.uint8)
    picture[..., 0] = np.where(shore > 0.5, (height / TOP).clip(0, 1) * 255, 0).round()
    picture[..., 1] = (shore * 255).round()
    Image.fromarray(picture).save(OUT, lossless=True, method=6)
    print(OUT.name, picture.shape, OUT.stat().st_size // 1024, "KB")


main(sys.argv[1], sys.argv[2])
