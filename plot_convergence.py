"""Plot median GA optimality gaps from the benchmark's convergence CSV."""

import argparse
import csv
from collections import defaultdict
from math import ceil
from pathlib import Path
from statistics import median

from benchmark_assignment import SETTINGS


COLORS = ("#1d4ed8", "#9333ea", "#047857", "#b45309", "#be123c", "#475569")


def plot(source, target):
    data = defaultdict(list)
    with source.open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            key = int(row["size"]), row["setting"], int(row["generation"])
            data[key].append(float(row["gap_percent"]))

    sizes = (5, 10, 20)
    horizon = max(generation for _, _, generation in data)
    width, height = 970, 455
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        'role="img" aria-labelledby="title description">',
        '<title id="title">Median best-cost gap to the LP optimum</title>',
        '<desc id="description">One panel per task count. Curves show the median '
        'percentage gap across three matrices and five GA seeds.</desc>',
        '<rect width="100%" height="100%" fill="white"/>',
        '<g font-family="sans-serif" fill="#172554" font-size="12">',
        '<text x="30" y="38" font-size="23" font-weight="bold">Median best-cost gap to the LP optimum</text>',
        '<text x="30" y="62">Three matrices × five seeds per size and setting. Panel y-axis scales vary.</text>',
    ]
    for index, size in enumerate(sizes):
        left, top = 62 + index * 310, 113
        plot_width, plot_height = 265, 212
        curves = {
            setting: [(g, median(data[size, setting, g]))
                      for g in range(horizon + 1) if (size, setting, g) in data]
            for setting in SETTINGS
        }
        upper = max(10, 20 * ceil(max(gap for curve in curves.values() for _, gap in curve) / 20))
        parts.append(f'<text x="{left}" y="{top - 12}" font-weight="bold">{size} workers</text>')
        for step in range(5):
            y = top + step * plot_height / 4
            gap = upper * (4 - step) / 4
            parts.append(f'<path d="M {left} {y} h {plot_width}" stroke="#e2e8f0"/>')
            parts.append(f'<text x="{left-6}" y="{y+4}" text-anchor="end">{gap:g}%</text>')
        for step in range(5):
            x = left + step * plot_width / 4
            generation = horizon * step / 4
            parts.append(f'<text x="{x}" y="{top+plot_height+20}" text-anchor="middle">{generation:g}</text>')
        for color, (setting, points) in zip(COLORS, curves.items()):
            coords = " ".join(
                f"{left + g * plot_width / horizon:.2f},{top + (1-gap/upper)*plot_height:.2f}"
                for g, gap in points
            )
            dashed = ' stroke-dasharray="5 4"' if setting == "longer-run" else ""
            parts.append(f'<polyline fill="none" stroke="{color}" stroke-width="2"{dashed} points="{coords}"/>')
    parts.append('<text x="485" y="371" text-anchor="middle">Generation</text>')
    for index, (color, label) in enumerate(zip(COLORS, SETTINGS)):
        x, y = 62 + (index % 3) * 310, 402 + (index // 3) * 23
        dashed = ' stroke-dasharray="5 4"' if label == "longer-run" else ""
        parts.append(f'<path d="M {x} {y-4} h 24" stroke="{color}" stroke-width="2"{dashed}/>')
        parts.append(f'<text x="{x+32}" y="{y}">{label.replace("-", " ")}</text>')
    parts.append("</g></svg>")
    target.write_text("\n".join(parts) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    plot(args.source, args.target)
