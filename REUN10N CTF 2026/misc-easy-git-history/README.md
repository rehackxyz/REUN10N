# Repo

**Category:** misc · **Difficulty:** easy · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> A repository with a clean working tree and a commit message about a token
> being removed. The token is not in the working tree.

## What you get

| file | notes |
|------|-------|
| `dist/paperdesk-repo/` | the repository, with `.git/` |

## Objective

Recover the value that was removed.

## Notes

* No guessing: `.git` is a content-addressed database, and deleting a file in a
  new commit does not delete anything from it.
* You can inspect history without checking anything out — read objects, do not
  detach your working tree.
* Look at which files existed in earlier commits, not just in `HEAD`.
