#!/usr/bin/env python3
"""Solution for misc-crate-run ("crate-run").

A Sokoban clone shipped as a binary: three rooms, push every crate onto a goal.
Nothing here is a trick — the game is a search problem, and the intended solve
is to write the search.

The solver reads the room from the program's own rendering, runs a breadth-first
search over (player position, crate positions), and feeds back the winning move
string. The state space is small because the boards are small; the BFS keeps
parents instead of full paths so it stays within a few tens of megabytes.

Usage:  python3 solution/solve.py [--binary dist/crate-run]
"""
import argparse
import pathlib
import re
import subprocess
import sys
from collections import deque

ROOT = pathlib.Path(__file__).resolve().parent.parent
BOARD_CHARS = set("# .$*@+")
MOVES = ((-1, 0, "k"), (1, 0, "j"), (0, -1, "h"), (0, 1, "l"))
FLAG_RE = re.compile(r"rectf26\{[^}]+\}")


def parse_board(block: list[str]):
    walls, goals, crates = set(), set(), set()
    player = None
    for r, row in enumerate(block):
        for c, ch in enumerate(row):
            if ch == "#":
                walls.add((r, c))
            elif ch == ".":
                goals.add((r, c))
            elif ch == "$":
                crates.add((r, c))
            elif ch == "*":
                crates.add((r, c)); goals.add((r, c))
            elif ch == "@":
                player = (r, c)
            elif ch == "+":
                player = (r, c); goals.add((r, c))
    return walls, goals, frozenset(crates), player


def floor_distances(walls, goals, cells):
    """Steps from every cell to the nearest goal, ignoring crates (admissible)."""
    dist = {}
    q = deque()
    for g in goals:
        dist[g] = 0
        q.append(g)
    while q:
        r, c = q.popleft()
        for dr, dc, _ch in MOVES:
            n = (r + dr, c + dc)
            if n in walls or n in dist or n not in cells:
                continue
            dist[n] = dist[(r, c)] + 1
            q.append(n)
    return dist


def dead_corners(walls, goals, cells):
    """Cells a crate can never leave: wall on two perpendicular sides."""
    dead = set()
    for (r, c) in cells:
        if (r, c) in goals:
            continue
        up, down = (r - 1, c) in walls, (r + 1, c) in walls
        left, right = (r, c - 1) in walls, (r, c + 1) in walls
        if (up or down) and (left or right):
            dead.add((r, c))
    return dead


def solve(walls, goals, crates, player, cap=2_000_000):
    """A* over (player, crates); returns the move string or None.

    Two things keep it small: the heuristic (each crate still needs at least
    the number of steps to its nearest goal) and deadlock pruning (a crate
    parked in a corner that is not a goal can never come back).
    """
    cells = {(r, c) for r in range(-2, 20) for c in range(-2, 20)} - walls
    dist = floor_distances(walls, goals, cells)
    dead = dead_corners(walls, goals, cells)

    def heuristic(cs):
        total = 0
        for crate in cs:
            d = dist.get(crate)
            if d is None:
                return None                     # crate can never reach a goal
            total += d
        return total

    start = (player, tuple(sorted(crates)))
    h0 = heuristic(start[1])
    if h0 is None:
        return None
    if not crates - goals:
        return ""

    import heapq
    open_heap = [(h0, 0, start)]
    best = {start: 0}
    parent = {start: None}

    while open_heap:
        _f, g, state = heapq.heappop(open_heap)
        if best.get(state, 1 << 30) < g:
            continue
        p, cs = state
        cs_set = set(cs)
        for dr, dc, ch in MOVES:
            np = (p[0] + dr, p[1] + dc)
            if np in walls:
                continue
            ncs = cs
            if np in cs_set:
                beyond = (np[0] + dr, np[1] + dc)
                if beyond in walls or beyond in cs_set or beyond in dead:
                    continue
                ncs = tuple(sorted((cs_set - {np}) | {beyond}))
            nxt = (np, ncs)
            ng = g + 1
            if ng >= best.get(nxt, 1 << 30):
                continue
            h = heuristic(ncs)
            if h is None:
                continue
            best[nxt] = ng
            parent[nxt] = (state, ch)
            if set(ncs) <= goals:
                out, cur = [], nxt
                while parent[cur] is not None:
                    cur, move = parent[cur]
                    out.append(move)
                return "".join(reversed(out))
            heapq.heappush(open_heap, (ng + h, ng, nxt))
            if len(best) > cap:
                return None
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--binary", default=str(ROOT / "dist" / "crate-run"))
    args = ap.parse_args()

    proc = subprocess.Popen([args.binary], stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, text=True, bufsize=1)
    buf = ""
    rooms = 0
    while True:
        chunk = proc.stdout.read(1)
        if chunk == "":
            break
        buf += chunk
        if not buf.endswith("moves> "):
            continue

        body = buf[: -len("moves> ")]
        block: list[str] = []
        for line in body.splitlines():
            if line and set(line) <= BOARD_CHARS and len(line) > 2:
                block.append(line)
            elif block:
                block = []
        if not block:
            print("[-] could not read a board")
            return 1

        walls, goals, crates, player = parse_board(block)
        path = solve(walls, goals, crates, player)
        if path is None:
            print(f"[-] room {rooms + 1} not solvable")
            return 1
        rooms += 1
        print(f"[*] room {rooms}: {len(crates)} crates, {len(path)} moves")
        proc.stdin.write(path + "\n")
        proc.stdin.flush()
        buf = ""

    out = proc.stdout.read() if proc.poll() is None else ""
    text = buf + out
    m = FLAG_RE.search(text)
    if not m:
        print("[-] no flag; tail of output:")
        print(text[-500:])
        return 1
    print(m.group(0))
    print(m.group(0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
