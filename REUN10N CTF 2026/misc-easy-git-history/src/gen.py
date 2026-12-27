#!/usr/bin/env python3
"""A tiny git repo: the flag is committed, then removed in a later commit."""
import os, pathlib, shutil, subprocess, tempfile

flag = "rectf26{g1t_h15t0ry_d03snt_f0rg3t}"
root = pathlib.Path(__file__).resolve().parent.parent
work = pathlib.Path(tempfile.mkdtemp())
env = {
    "PATH": os.environ["PATH"],
    "GIT_AUTHOR_NAME": "paperdesk", "GIT_AUTHOR_EMAIL": "dev@paperdesk.local",
    "GIT_COMMITTER_NAME": "paperdesk", "GIT_COMMITTER_EMAIL": "dev@paperdesk.local",
    "GIT_AUTHOR_DATE": "2026-02-11T09:14:00+00:00",
    "GIT_COMMITTER_DATE": "2026-02-11T09:14:00+00:00",
    "HOME": str(work),
}

def git(*args, date=None):
    e = dict(env)
    if date:
        e["GIT_AUTHOR_DATE"] = e["GIT_COMMITTER_DATE"] = date
    subprocess.run(["git", *args], cwd=work, env=e, check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

git("init", "-q", "-b", "main")
(work / "README.md").write_text("paperdesk tooling\n")
git("add", "README.md"); git("commit", "-qm", "initial import", date="2026-02-11T09:14:00+00:00")
(work / "app.conf").write_text("mode = production\nendpoint = https://desk.paperdesk.local\n")
(work / "secrets").mkdir()
(work / "secrets" / "deploy-token").write_text(flag + "\n")
git("add", "-A"); git("commit", "-qm", "add deployment token for staging", date="2026-02-11T10:02:00+00:00")
(work / "secrets" / "deploy-token").unlink()
(work / ".gitignore").write_text("secrets/\n")
git("add", "-A"); git("commit", "-qm", "remove token from the tree (it was only used once)",
                      date="2026-02-12T16:40:00+00:00")
(work / "README.md").write_text("paperdesk tooling\n\nsee docs/ for the deploy notes.\n")
git("add", "-A"); git("commit", "-qm", "docs", date="2026-02-13T08:00:00+00:00")

dst = root / "dist" / "paperdesk-repo"
if dst.exists():
    shutil.rmtree(dst)
shutil.copytree(work / ".git", dst / ".git")
# a working tree without the secrets, as the vendor shipped it
for f in ("README.md", ".gitignore", "app.conf"):
    shutil.copy(work / f, dst / f)
shutil.rmtree(work)
print("wrote", dst)
