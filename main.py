"""Fastest Python 3.13 maze shortest-path solver.

Reads every maze from the single file in the input directory and writes
one line per maze (fewest 4-directional moves from S to E, or -1) to the
matching file in the output directory.

Method: bidirectional breadth-first search, one level at a time, alternating
sides, over a byte grid padded with a wall border so neighbour checks need
no bounds tests.  The two searches meet in the middle, so on open and
looped mazes far less of the grid is visited than a one-sided search
visits.  A maze is solved as soon as a level expanded from one side
touches a cell the other side has already reached, and the smallest
meeting distance of that level is the answer: with the sides expanded
in strict alternation, no shorter path can still be undiscovered at
that point (any undiscovered meeting would need a deeper level from
at least one side).  The minimum is taken over the whole level, not
the first meeting cell found: returning the first one can overshoot
when another cell of the same level meets the other side closer.

Standard library only.  Run as: python3 -P -s main.py
"""

import os

WALL = 35  # ord('#')


def _solve_one(rows):
    """Shortest S->E distance in one maze given as a list of byte rows."""
    r = len(rows)
    c = len(rows[0])
    w = c + 2  # padded row width

    # Padded grid: '#' border, maze rows inside.
    grid = bytearray(b"#" * (w * (r + 2)))
    s = e = -1
    for i, row in enumerate(rows):
        base = (i + 1) * w + 1
        grid[base:base + c] = row
        j = row.find(b"S")
        if j >= 0:
            s = base + j
        j = row.find(b"E")
        if j >= 0:
            e = base + j

    if s == e:  # cannot happen per the brief (S and E differ), be safe
        return 0

    n = w * (r + 2)
    ds = [-1] * n
    de = [-1] * n
    ds[s] = 0
    de[e] = 0
    front_s = [s]
    front_e = [e]
    depth_s = 0
    depth_e = 0

    while front_s and front_e:
        # --- expand one level from S ---
        depth_s += 1
        nxt = []
        ap = nxt.append
        best = -1
        for p in front_s:
            q = p - 1
            if grid[q] != WALL and ds[q] < 0:
                ds[q] = depth_s
                if de[q] >= 0 and (best < 0 or depth_s + de[q] < best):
                    best = depth_s + de[q]
                ap(q)
            q = p + 1
            if grid[q] != WALL and ds[q] < 0:
                ds[q] = depth_s
                if de[q] >= 0 and (best < 0 or depth_s + de[q] < best):
                    best = depth_s + de[q]
                ap(q)
            q = p - w
            if grid[q] != WALL and ds[q] < 0:
                ds[q] = depth_s
                if de[q] >= 0 and (best < 0 or depth_s + de[q] < best):
                    best = depth_s + de[q]
                ap(q)
            q = p + w
            if grid[q] != WALL and ds[q] < 0:
                ds[q] = depth_s
                if de[q] >= 0 and (best < 0 or depth_s + de[q] < best):
                    best = depth_s + de[q]
                ap(q)
        if best >= 0:
            return best
        front_s = nxt
        if not front_s:
            break
        # --- expand one level from E ---
        depth_e += 1
        nxt = []
        ap = nxt.append
        best = -1
        for p in front_e:
            q = p - 1
            if grid[q] != WALL and de[q] < 0:
                de[q] = depth_e
                if ds[q] >= 0 and (best < 0 or depth_e + ds[q] < best):
                    best = depth_e + ds[q]
                ap(q)
            q = p + 1
            if grid[q] != WALL and de[q] < 0:
                de[q] = depth_e
                if ds[q] >= 0 and (best < 0 or depth_e + ds[q] < best):
                    best = depth_e + ds[q]
                ap(q)
            q = p - w
            if grid[q] != WALL and de[q] < 0:
                de[q] = depth_e
                if ds[q] >= 0 and (best < 0 or depth_e + ds[q] < best):
                    best = depth_e + ds[q]
                ap(q)
            q = p + w
            if grid[q] != WALL and de[q] < 0:
                de[q] = depth_e
                if ds[q] >= 0 and (best < 0 or depth_e + ds[q] < best):
                    best = depth_e + ds[q]
                ap(q)
        if best >= 0:
            return best
        front_e = nxt

    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"

    try:
        names = os.listdir(in_dir)
    except OSError:
        names = []
    names = [nm for nm in names if nm.endswith(".in")]
    if not names:
        # No input file: still exit 0 (and make sure /output exists).
        try:
            os.makedirs(out_dir, exist_ok=True)
        except OSError:
            pass
        return

    names.sort()
    for name in names:
        in_path = os.path.join(in_dir, name)
        try:
            with open(in_path, "rb") as fh:
                data = fh.read()
        except OSError:
            data = b""
        out = []
        if data:
            # Mazes are separated by exactly one empty line; the file
            # ends with a newline after the last maze's last row.
            for chunk in data.split(b"\n\n"):
                rows = chunk.split(b"\n")
                if rows and rows[-1] == b"":
                    rows.pop()
                if not rows:
                    continue
                out.append(str(_solve_one(rows)))
        stem = name[:-3] if name.endswith(".in") else name
        out_path = os.path.join(out_dir, stem + ".out")
        try:
            os.makedirs(out_dir, exist_ok=True)
            with open(out_path, "wb") as fh:
                fh.write(("\n".join(out) + ("\n" if out else "")).encode())
        except OSError:
            pass


if __name__ == "__main__":
    main()
