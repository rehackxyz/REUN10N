/*
 * crate-run — three rooms, three problems.
 *
 * hjkl (or wasd) move; push a crate by walking into it. A crate on a goal is a
 * *. Put every crate on a goal in each room and the vault gives up its code.
 */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>

#define MAXR 16
#define MAXC 20
#define MAXCrates 8

static const char *LEVELS[3][MAXR] = {
    {   /* warm-up */
        "##########",
        "#  ...   #",
        "#  $$$   #",
        "#   @    #",
        "#        #",
        "##########",
        NULL },
    {   /* the pocket */
        "###########",
        "#    @    #",
        "#  $ $ $  #",
        "#         #",
        "#   #.#   #",
        "#   #.#   #",
        "#   #.#   #",
        "#         #",
        "###########",
        NULL },
    {   /* the cross */
        "#########",
        "#   #   #",
        "# $ # . #",
        "#   #   #",
        "# @     #",
        "#   #   #",
        "# $ # . #",
        "#   #   #",
        "#########",
        NULL },
};

static char grid[MAXR][MAXC];
static int rows, cols;
static int pr, pc;
static int ncr;
static int cr[MAXCrates], cc[MAXCrates];

static void load_level(int idx)
{
    rows = 0;
    while (idx < 3 && LEVELS[idx][rows] != NULL) {
        strncpy(grid[rows], LEVELS[idx][rows], MAXC - 1);
        grid[rows][MAXC - 1] = '\0';
        rows++;
    }
    cols = (int) strlen(grid[0]);
    ncr = 0;
    for (int r = 0; r < rows; r++) {
        for (int c = 0; c < cols; c++) {
            if (grid[r][c] == '@') { pr = r; pc = c; grid[r][c] = ' '; }
            else if (grid[r][c] == '$') { cr[ncr] = r; cc[ncr++] = c; grid[r][c] = ' '; }
        }
    }
}

static int is_wall(int r, int c)
{
    return grid[r][c] == '#';
}

static void draw(int level)
{
    printf("crate-run :: room %d/3   (hjkl or wasd, q quits)\n", level + 1);
    for (int r = 0; r < rows; r++) {
        for (int c = 0; c < cols; c++) {
            char ch = grid[r][c];
            int crate = 0, here = (r == pr && c == pc);
            for (int i = 0; i < ncr; i++)
                if (cr[i] == r && cc[i] == c) crate = 1;
            if (crate) putchar(ch == '.' ? '*' : '$');
            else if (here) putchar(ch == '.' ? '+' : '@');
            else putchar(ch);
        }
        putchar('\n');
    }
    fflush(stdout);
}

static int solved(void)
{
    for (int i = 0; i < ncr; i++)
        if (grid[cr[i]][cc[i]] != '.') return 0;
    return 1;
}

static int try_move(int dr, int dc)
{
    int nr = pr + dr, nc = pc + dc;
    if (is_wall(nr, nc)) return 0;
    for (int i = 0; i < ncr; i++) {
        if (cr[i] == nr && cc[i] == nc) {
            int br = nr + dr, bc = nc + dc;
            if (is_wall(br, bc)) return 0;
            for (int j = 0; j < ncr; j++)
                if (cr[j] == br && cc[j] == bc) return 0;
            cr[i] = br; cc[i] = bc;
            break;
        }
    }
    pr = nr; pc = nc;
    return 1;
}

int main(void)
{
    static const char *FLAG = "rectf26{s0k0b4n_b0ts_n33d_re4l_s34rch}";
    char line[512];

    printf("crate-run 1.0 — push every crate onto a goal.\n");
    for (int level = 0; level < 3; level++) {
        load_level(level);
        for (;;) {
            draw(level);
            if (solved()) break;
            printf("moves> ");
            fflush(stdout);
            if (!fgets(line, sizeof line, stdin)) return 0;
            if (line[0] == 'q') { printf("bye\n"); return 0; }
            for (char *p = line; *p; p++) {
                int dr = 0, dc = 0;
                switch (*p) {
                case 'k': case 'w': dr = -1; break;
                case 'j': case 's': dr = 1;  break;
                case 'h': case 'a': dc = -1; break;
                case 'l': case 'd': dc = 1;  break;
                default: continue;
                }
                try_move(dr, dc);
                if (solved()) break;
            }
        }
        printf("room %d cleared.\n\n", level + 1);
    }
    printf("all three rooms cleared.\n");
    printf("%s\n", FLAG);
    return 0;
}
