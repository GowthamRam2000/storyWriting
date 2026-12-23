"""Draws public/images/world/india.webp: how far each point is from India's boundary.

The boundary is Natural Earth's (public domain), in the edition that follows the
Survey of India. Get ne_10m_admin_0_countries_ind.geojson from
github.com/nvkelso/natural-earth-vector, then:

    uv run --with numpy,scipy,pillow scripts/make-outline.py <file.geojson>
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

# As RELIEF in lib/geo.ts.
LON0, LON1, LAT0, LAT1 = 62, 100, 4, 38
WIDE, HIGH = 1216, 1088
FINE = 3
# Degrees from the line at which the picture runs to black or white.
REACH = 1.5
WORLD = Path(__file__).parent.parent / "public/images/world"
# Lakshadweep is too small for Natural Earth.
LAKSHADWEEP = [(71.5, 8.0), (74.2, 8.0), (74.2, 12.8), (71.5, 12.8)]


def main(source: str) -> None:
    size = (WIDE * FINE, HIGH * FINE)
    lands = Image.new("L", size, 0)
    pen = ImageDraw.Draw(lands)

    def fill(ring: list, value: int) -> None:
        pen.polygon([((p[0] - LON0) / (LON1 - LON0) * size[0], (LAT1 - p[1]) / (LAT1 - LAT0) * size[1]) for p in ring], fill=value)

    countries = json.loads(Path(source).read_text())["features"]
    # India last, so its claim lies over its neighbours'.
    for country in sorted(countries, key=lambda c: c["properties"]["ADM0_A3"] == "IND"):
        shape = country["geometry"]
        for part in shape["coordinates"] if shape["type"] == "MultiPolygon" else [shape["coordinates"]]:
            fill(part[0], 2 if country["properties"]["ADM0_A3"] == "IND" else 1)
    fill(LAKSHADWEEP, 2)

    # The sea goes to whichever shore is nearer, which keeps the line off India's own coast.
    owner = np.asarray(lands)
    nearest = ndimage.distance_transform_edt(owner == 0, return_distances=False, return_indices=True)
    india = owner[tuple(nearest)] == 2

    away = ndimage.distance_transform_edt(india) - ndimage.distance_transform_edt(~india)
    degrees = away * (LAT1 - LAT0) / size[1]
    grey = np.clip(0.5 + degrees / (2 * REACH), 0, 1) * 255
    small = Image.fromarray(grey.astype(np.float32)).resize((WIDE, HIGH), Image.Resampling.BOX)
    Image.fromarray(np.asarray(small).round().astype(np.uint8)).convert("RGB").save(WORLD / "india.webp", lossless=True, method=6)


main(sys.argv[1])
