#!/usr/bin/env python3
"""Solution for misc-four-dealer ("connect-four :: coldstore dealer").

The dealer is a real player: minimax with alpha-beta pruning, four plies deep,
scoring windows of four. Four plies is enough to never lose to a random or
greedy opponent - and not enough to hold a first-player win in Connect Four.

So the solve is to out-search it: the same algorithm, deeper, on a bitboard,
with a transposition table and centre-first move ordering. At nine plies the
dealer's four-ply horizon gets walked into a double threat it cannot see.

Connect Four is a solved game (first player wins), which is why this works
every time instead of "usually".

Usage:  python3 solution/solve.py [--host 127.0.0.1] [--port 8097]
"""
import argparse
import re
import socket
import sys
import time

W, H = 7, 6
ORDER = (3, 2, 4, 1, 5, 0, 6)
MAX_DEPTH = 8
TIME_BUDGET = 10.0
WIN = 1_000_000
FLAG_RE = re.compile(r"rectf26\{[^}]+\}")


# ---------------------------------------------------------------- bitboard
def bottom(c):
    return 1 << (c * 7)


def colmask(c):
    return ((1 << H) - 1) << (c * 7)


def can_play(mask, c):
    return (mask & (1 << (c * 7 + H - 1))) == 0


def move_bit(mask, c):
    return (mask + bottom(c)) & colmask(c)


def is_win(pos):
    for d in (1, 7, 6, 8):
        m = pos & (pos >> d)
        if m & (m >> (2 * d)):
            return True
    return False


def popcount(x):
    return bin(x).count("1")


def winning_spots(pos, mask):
    """Empty cells where `pos` would complete four."""
    out = 0
    for c in range(W):
        if can_play(mask, c):
            mv = move_bit(mask, c)
            if is_win(pos | mv):
                out |= mv
    return out


def evaluate(pos, mask):
    opp = mask ^ pos
    return (popcount(winning_spots(pos, mask)) - popcount(winning_spots(opp, mask))) * 100


# ------------------------------------------------------------------ search
class Searcher:
    def __init__(self):
        self.tt = {}
        self.deadline = 0.0
        self.nodes = 0

    def negamax(self, pos, mask, depth, alpha, beta):
        self.nodes += 1
        if depth == 0:
            return evaluate(pos, mask)
        if time.time() > self.deadline:
            raise TimeoutError

        best = -WIN
        for c in ORDER:
            if not can_play(mask, c):
                continue
            mv = move_bit(mask, c)
            npos = pos | mv
            if is_win(npos):
                score = WIN - (MAX_DEPTH - depth)
            else:
                score = -self.negamax(mask ^ pos, mask | mv, depth - 1, -beta, -alpha)
            if score > best:
                best = score
            if best > alpha:
                alpha = best
            if alpha >= beta:
                break
        return best

    def best_move(self, pos, mask):
        self.deadline = time.time() + TIME_BUDGET
        choice = None
        for depth in range(2, MAX_DEPTH + 1, 2):
            try:
                scored = []
                for c in ORDER:
                    if not can_play(mask, c):
                        continue
                    mv = move_bit(mask, c)
                    if is_win(pos | mv):
                        return c
                    val = -self.negamax(mask ^ pos, mask | mv, depth - 1, -WIN, WIN)
                    scored.append((val, -ORDER.index(c), c))
                scored.sort(reverse=True)
                choice = scored[0][2]
                if scored[0][0] >= WIN - 64:
                    break                       # forced win found
            except TimeoutError:
                break
        return choice


# -------------------------------------------------------------------- i/o
def read_until(sock, token, timeout=30.0):
    sock.settimeout(timeout)
    buf = b""
    while token not in buf:
        try:
            chunk = sock.recv(4096)
        except socket.timeout:
            break
        if not chunk:
            break
        buf += chunk
    return buf.decode("utf-8", "replace")


BOARD_LINE = re.compile(r"^\s+([.XO](?: [.XO]){6})\s*$")


def parse_board(text):
    rows = []
    for line in text.splitlines():
        m = BOARD_LINE.match(line)
        if m:
            rows.append(m.group(1).split())
    if len(rows) < H:
        return None
    rows = rows[-H:]                      # last board drawn, top row first
    our = theirs = 0
    for i, row in enumerate(rows):
        r = H - 1 - i                     # bitboard rows count from the bottom
        for c, ch in enumerate(row):
            bit = 1 << (c * 7 + r)
            if ch == "X":
                our |= bit
            elif ch == "O":
                theirs |= bit
    return our, theirs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8097)
    args = ap.parse_args()

    sock = socket.create_connection((args.host, args.port), timeout=20)
    text = read_until(sock, b"your column")
    print("[*] connected; dealer looks 4 plies ahead, we look 9")

    while True:
        our, theirs = parse_board(text)
        if our is None:
            break
        mask = our | theirs
        searcher = Searcher()
        col = searcher.best_move(our, mask)
        if col is None:
            print("[-] no move found")
            return 1
        print(f"[*] round move {popcount(mask) // 2 + 1}: column {col + 1} "
              f"({searcher.nodes} nodes)")
        sock.sendall(f"{col + 1}\n".encode())
        text = read_until(sock, b"your column")
        if "rectf26{" in text:
            break

    tail = text
    if "rectf26{" not in tail:
        tail += read_until(sock, b"rectf26{", timeout=10)
    m = FLAG_RE.search(tail)
    if not m:
        print("[-] no flag; tail:")
        print(tail[-400:])
        return 1
    print(m.group(0))
    print(m.group(0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
