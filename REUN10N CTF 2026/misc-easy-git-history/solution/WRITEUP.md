# Repo — solution

```
rectf26{g1t_h15t0ry_d03snt_f0rg3t}
```

## 1. The history shows the deletion

```
cfdf3b7 remove token from the tree (it was only used once)
A  .gitignore
D  secrets/deploy-token
b86bde9 add deployment token for staging
A  secrets/deploy-token
```

A `D` line is a promise: that blob is still in the object database, reachable
from commit `b86bde9`.

## 2. Read the object, do not check out

```bash
git rev-list --all --objects | grep deploy-token
git cat-file -p <sha>
rectf26{g1t_h15t0ry_d03snt_f0rg3t}
```

`--objects` lists every blob reachable from any ref, including ones no longer in
`HEAD`. That is the whole trick, and it is what `trufflehog`, `gitleaks` and
GitHub's secret scanning do against every commit they receive.

## 3. "Removed" is not "erased"

To actually purge data you must rewrite history and drop the old objects:

```bash
git filter-repo --path secrets/deploy-token --invert-paths
git reflog expire --expire=now --all
git gc --prune=now --aggressive
```

and every clone, fork and CI cache must be treated as compromised. In practice:
**rotate the secret first**, then clean up — a leaked token is leaked the moment
it is committed.

## 4. Real incidents

This is one of the most common findings in bug bounties: API keys committed,
deleted in the next commit, still served by the Git host's API forever. The
classes to check are `.env`, `*.pem`, `id_rsa`, config with tokens, and CI
secrets echoed into logs.

## 5. Reproducing

```bash
python3 src/gen.py
python3 solution/solve.py
```

## References

* Git internals, *Git Objects*:
  <https://git-scm.com/book/en/v2/Git-Internals-Git-Objects>
* `git-filter-repo`:
  <https://github.com/newren/git-filter-repo>
* GitHub docs, *Removing sensitive data from a repository*:
  <https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository>
* gitleaks: <https://github.com/gitleaks/gitleaks>
