#!/usr/bin/env python3
"""connect-four against the coldstore dealer.

You are X and move first. The dealer is a minimax player with alpha-beta
pruning and a fixed lookahead: it sees a few moves ahead, not the whole game.
Win three rounds in a row and the vault opens.
"""
import sys

ROWS, COLS = 6, 7
EMPTY, X, O = ".", "X", "O"
FLAG = "rectf26{d3pth_4_l0s3s_t0_d3pth_8}"
ROUNDS = 3
DEPTH = 4


def new_board():
    return [[EMPTY] * COLS for _ in range(ROWS)]


def show(board):
    print("   1 2 3 4 5 6 7")
    for r in range(ROWS):
        print(f"   " + " ".join(board[r]))
    print()


def drop(board, col, who):
    for r in range(ROWS - 1, -1, -1):
        if board[r][col] == EMPTY:
            board[r][col] = who
            return r
    return None


def undo(board, col, row):
    board[row][col] = EMPTY


def wins(board, who):
    for r in range(ROWS):
        for c in range(COLS):
            if board[r][c] != who:
                continue
            for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
                rr, cc, n = r, c, 0
                while 0 <= rr < ROWS and 0 <= cc < COLS and board[rr][cc] == who:
                    n += 1
                    rr += dr
                    cc += dc
                if n >= 4:
                    return True
    return False


def full(board):
    return all(board[0][c] != EMPTY for c in range(COLS))


def heuristic(board, who):
    """Window score: what a shallow search can see."""
    score = 0
    me, them = who, (O if who == X else X)
    for r in range(ROWS):
        for c in range(COLS):
            for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
                cells = []
                for k in range(4):
                    rr, cc = r + dr * k, c + dc * k
                    if not (0 <= rr < ROWS and 0 <= cc < COLS):
                        cells = []
                        break
                    cells.append(board[rr][cc])
                if not cells:
                    continue
                if them in cells and me in cells:
                    continue
                if me in cells:
                    score += cells.count(me) ** 2
                elif them in cells:
                    score -= cells.count(them) ** 2 * 1.05
    return score


def search(board, depth, alpha, beta, who, turn):
    if wins(board, who):
        return (10 ** 6 - (DEPTH - depth)) if who == O else (-10 ** 6 + (DEPTH - depth))
    if depth == 0 or full(board):
        return heuristic(board, O)

    if turn == O:
        best = -10 ** 9
        for col in (3, 2, 4, 1, 5, 0, 6):
            row = drop(board, col, O)
            if row is None:
                continue
            val = search(board, depth - 1, alpha, beta, who, X)
            undo(board, col, row)
            best = max(best, val)
            alpha = max(alpha, val)
            if alpha >= beta:
                break
        return best
    best = 10 ** 9
    for col in (3, 2, 4, 1, 5, 0, 6):
        row = drop(board, col, X)
        if row is None:
            continue
        val = search(board, depth - 1, alpha, beta, who, O)
        undo(board, col, row)
        best = min(best, val)
        beta = min(beta, val)
        if alpha >= beta:
            break
    return best


def dealer_move(board):
    best_col, best_val = None, -10 ** 9
    for col in (3, 2, 4, 1, 5, 0, 6):
        row = drop(board, col, O)
        if row is None:
            continue
        val = search(board, DEPTH - 1, -10 ** 9, 10 ** 9, O, X)
        undo(board, col, row)
        if val > best_val:
            best_col, best_val = col, val
    return best_col


def main():
    print("connect-four :: coldstore dealer")
    print(f"You are X and move first. The dealer looks {DEPTH} plies ahead.")
    print(f"Win {ROUNDS} rounds in a row to open the vault.\n")
    wins_needed, streak = ROUNDS, 0

    while streak < wins_needed:
        board = new_board()
        print(f"-- round {streak + 1}/{wins_needed} --")
        show(board)
        while True:
            sys.stdout.write("your column (1-7): ")
            sys.stdout.flush()
            line = sys.stdin.readline()
            if not line:
                return
            line = line.strip()
            if line in ("q", "quit"):
                print("the vault stays shut")
                return
            try:
                col = int(line) - 1
            except ValueError:
                print("1-7 please")
                continue
            if not (0 <= col < COLS) or board[0][col] != EMPTY:
                print("that column is full")
                continue
            drop(board, col, X)
            show(board)
            if wins(board, X):
                print("you win the round.")
                streak += 1
                break
            if full(board):
                print("a draw. the streak resets.")
                streak = 0
                break
            col = dealer_move(board)
            drop(board, col, O)
            print(f"dealer plays column {col + 1}")
            show(board)
            if wins(board, O):
                print("the dealer wins. the streak resets.\n")
                streak = 0
                break
            if full(board):
                print("a draw. the streak resets.\n")
                streak = 0
                break

    print("three in a row. the vault opens.")
    print(FLAG)


if __name__ == "__main__":
    main()
