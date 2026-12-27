/*
 * Kobold's Vault — a small terminal RPG.
 *
 * The kobold king's vault is said to hold a treasure beyond price. Scavenge
 * the ruins, buy gear, and (if you can) reach the vault itself.
 *
 * Deliberately vulnerable, for the CTF: this is a game you are meant to break.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#include "flag.h"   /* ENC_FLAG / ENC_FLAG_LEN / FLAG_XOR (generated at build) */

#define ITEM_POTION  0
#define ITEM_SWORD   1
#define ITEM_SHIELD  2
#define ITEM_KEY     3
#define NUM_ITEMS    4

static const char *item_names[NUM_ITEMS] = {"potion", "sword", "shield", "vault key"};
/* The vault key is priced at 2^31: multiply by a small qty and the product
 * wraps to 0 in 32-bit arithmetic (integer overflow). */
static const uint32_t item_prices[NUM_ITEMS] = {10u, 100u, 150u, 0x80000000u};

static uint32_t gold = 500;
static uint32_t inv[NUM_ITEMS];
static char g_name[32] = "adventurer";

static int has_key(void) { return inv[ITEM_KEY] > 0; }

/* ---------- the win condition (ret2win target) ---------- */
static void open_vault(void) {
    char flag[ENC_FLAG_LEN + 1];
    size_t i;
    for (i = 0; i < ENC_FLAG_LEN; i++)
        flag[i] = (char)(ENC_FLAG[i] ^ FLAG_XOR);
    flag[ENC_FLAG_LEN] = '\0';
    printf("\n  *** THE GRAND VAULT OPENS ***\n\n  %s\n\n", flag);
    fflush(stdout);
    exit(0);
}

/* ---------- vulnerable save loader ---------- */
static void restore_name(FILE *f) {
    char name[32];
    uint32_t name_len;

    if (fread(&name_len, 4, 1, f) != 1)
        return;
    if (name_len > 0)
        fread(name, 1, name_len, f);   /* CWE-121: no bounds check on name[32] */

    strncpy(g_name, name, sizeof(g_name) - 1);
    g_name[sizeof(g_name) - 1] = '\0';
}

static void save_game(void) {
    char path[64];
    FILE *f;
    uint32_t nl;

    if (!has_key()) {
        printf("the backup ledger belongs to the vault; you need the vault key.\n");
        return;
    }
    printf("save path: "); fflush(stdout);
    if (!fgets(path, sizeof(path), stdin)) return;
    path[strcspn(path, "\n")] = '\0';
    f = fopen(path, "wb");
    if (!f) { printf("cannot write save.\n"); return; }
    nl = (uint32_t)strlen(g_name);
    fwrite(&nl, 4, 1, f);
    fwrite(g_name, 1, nl, f);
    fwrite(&gold, 4, 1, f);
    for (int i = 0; i < NUM_ITEMS; i++) fwrite(&inv[i], 4, 1, f);
    fclose(f);
    printf("saved.\n");
}

static void load_game(void) {
    char path[64];
    FILE *f;

    if (!has_key()) {
        printf("the backup ledger belongs to the vault; you need the vault key.\n");
        return;
    }
    printf("load path: "); fflush(stdout);
    if (!fgets(path, sizeof(path), stdin)) return;
    path[strcspn(path, "\n")] = '\0';
    f = fopen(path, "rb");
    if (!f) { printf("no such save.\n"); return; }
    restore_name(f);
    fclose(f);
    printf("restored as %s\n", g_name);
}

/* ---------- the rest of the game ---------- */
static void help(void) {
    printf(
        "commands:\n"
        "  explore           scavenge 100 gold in the ruins\n"
        "  shop              list items and prices\n"
        "  buy <idx> <qty>   buy an item\n"
        "  inventory         show your pack\n"
        "  save              write a backup (needs the vault key)\n"
        "  load              restore a backup (needs the vault key)\n"
        "  vault             try the grand vault\n"
        "  help              this list\n"
        "  quit              leave\n");
}

int main(void) {
    char line[256];

    setvbuf(stdout, NULL, _IONBF, 0);
    setvbuf(stdin, NULL, _IONBF, 0);

    printf("=== KOBOLD'S VAULT ===\n");
    printf("Deep under the kobold warrens lies a vault of unthinkable wealth.\n");
    printf("You start with %u gold. Type 'help' for commands.\n\n", gold);

    for (;;) {
        printf("> "); fflush(stdout);
        if (!fgets(line, sizeof(line), stdin)) break;
        line[strcspn(line, "\n")] = '\0';

        if (!strcmp(line, "help")) {
            help();
        } else if (!strcmp(line, "quit") || !strcmp(line, "exit")) {
            break;
        } else if (!strcmp(line, "explore")) {
            gold += 100;
            printf("you poke through the rubble and find 100 gold (now %u).\n", gold);
        } else if (!strcmp(line, "shop")) {
            for (int i = 0; i < NUM_ITEMS; i++)
                printf("  %d  %-10s %u gold\n", i, item_names[i], item_prices[i]);
        } else if (!strncmp(line, "buy", 3)) {
            int idx; unsigned int qty;
            if (sscanf(line, "buy %d %u", &idx, &qty) == 2) {
                if (idx < 0 || idx >= NUM_ITEMS) {
                    printf("no such item.\n");
                } else {
                    uint32_t total = item_prices[idx] * qty;   /* CWE-190 */
                    if (gold >= total) {
                        gold -= total;
                        inv[idx] += qty;
                        printf("bought %u x %s (spent %u gold).\n", qty, item_names[idx], total);
                    } else {
                        printf("not enough gold (need %u).\n", total);
                    }
                }
            } else {
                printf("usage: buy <idx> <qty>\n");
            }
        } else if (!strcmp(line, "inventory")) {
            printf("gold: %u\n", gold);
            for (int i = 0; i < NUM_ITEMS; i++)
                if (inv[i] > 0) printf("  %u x %s\n", inv[i], item_names[i]);
            if (!has_key() && gold == 0)
                printf("  (your pack is empty)\n");
        } else if (!strcmp(line, "save")) {
            save_game();
        } else if (!strcmp(line, "load")) {
            load_game();
        } else if (!strcmp(line, "vault")) {
            if (has_key())
                printf("the key turns... but the vault will not open from here.\n");
            else
                printf("the vault is sealed. you need the vault key.\n");
        } else {
            printf("unknown command (try 'help').\n");
        }
    }
    return 0;
}
