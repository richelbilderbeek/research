#!/usr/bin/env python3
"""Create the pictures used by docs/stylesheets/research.css.

Creates a simulated phylogenetic tree (a pure-birth tree)
with a DNA alignment evolved along its branches.

Usage:

    python3 scripts/create_theme_pictures.py
"""

import random
from pathlib import Path

PICS = Path(__file__).resolve().parent.parent / "docs" / "pics"
BASE_COLORS = {"A": "#7bc47f", "C": "#6db3e8", "G": "#f2c14e", "T": "#ee7f6d"}
N_TIPS = 8
N_BASES = 14
TREE_WIDTH = 150
ROW_HEIGHT = 14
BASE_WIDTH = 9
LEFT = 14
TOP = 8


def mutate(sequence, duration, rng):
    """Let each base change with a probability that depends on time."""
    return [
        rng.choice("ACGT") if rng.random() < 0.55 * duration else base
        for base in sequence
    ]


def create_tree(rng):
    """Simulate a tree, by splitting a random branch at each time."""
    root = {"start": 0.0, "children": []}
    alive = [root]
    times = [0.0, 0.16, 0.3, 0.42, 0.55, 0.66, 0.78]
    for time in times[: N_TIPS - 1]:
        parent = alive.pop(rng.randrange(len(alive)))
        parent["end"] = time
        parent["children"] = [{"start": time, "children": []} for _ in range(2)]
        alive += parent["children"]
    for tip in alive:
        tip["end"] = 1.0
    return root


def draw(node, sequence, rng, rows, lines, blocks):
    """Draw a branch with all its descendants, returns its y coordinate."""
    sequence = mutate(sequence, node["end"] - node["start"], rng)
    x_begin = LEFT + node["start"] * TREE_WIDTH
    x_end = LEFT + node["end"] * TREE_WIDTH
    if node["children"]:
        ys = [draw(c, sequence, rng, rows, lines, blocks) for c in node["children"]]
        y = sum(ys) / 2
        lines.append(f"M{x_end:.1f} {ys[0]:.1f}V{ys[1]:.1f}")
    else:
        y = TOP + ROW_HEIGHT * (len(rows) + 0.5)
        rows.append(y)
        for i, base in enumerate(sequence):
            blocks.append(
                f'<rect x="{x_end + 12 + i * BASE_WIDTH:.1f}" y="{y - 5:.1f}" '
                f'width="{BASE_WIDTH - 1}" height="10" fill="{BASE_COLORS[base]}"/>'
            )
        blocks.append(f'<circle cx="{x_end:.1f}" cy="{y:.1f}" r="3" fill="#ffffff"/>')
    lines.append(f"M{x_begin:.1f} {y:.1f}H{x_end:.1f}")
    return y


def main():
    rng = random.Random(20200918)
    lines, blocks, rows = [], [], []
    root = create_tree(rng)
    y = draw(root, rng.choices("ACGT", k=N_BASES), rng, rows, lines, blocks)
    lines.append(f"M2 {y:.1f}H{LEFT}")
    width = LEFT + TREE_WIDTH + 12 + N_BASES * BASE_WIDTH + 4
    height = 2 * TOP + ROW_HEIGHT * N_TIPS
    (PICS / "phylogeny.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">\n'
        f'<path d="{"".join(lines)}" fill="none" stroke="#ffffff" '
        'stroke-width="2" stroke-linecap="square"/>\n' + "\n".join(blocks) + "\n</svg>\n",
        encoding="utf-8",
    )
    # A small clade, shown before each section title
    (PICS / "clade.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">\n'
        '<path d="M1 13H7M7 7V19M7 19H19M7 7H12M12 3V11M12 3H19M12 11H19" '
        'fill="none" stroke="#2a7f8e" stroke-width="2" stroke-linecap="square"/>\n'
        '<circle cx="20" cy="3" r="2.6" fill="#7bc47f"/>\n'
        '<circle cx="20" cy="11" r="2.6" fill="#f2c14e"/>\n'
        '<circle cx="20" cy="19" r="2.6" fill="#ee7f6d"/>\n</svg>\n',
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
