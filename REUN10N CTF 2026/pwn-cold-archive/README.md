# Cold Archive

**Category:** pwn · **Difficulty:** hard · **Flag:** `rectf26{...}` · **Points:** 500 (dynamic)

> The vault appliance in rack B4 only has one job: hold blobs until the
> compliance window closes. The vendor shipped 2.4.1 last spring and never
> published a changelog.

A tiny ingest daemon runs on the appliance. It keeps up to sixteen blobs,
lets an operator inspect, amend and purge them, and then it goes back to
waiting. There is no network protocol beyond raw stdio, and no authentication
in front of it — physical access to the console port is the security model.

```
nc <host> 1337
```

## What you get

| file | notes |
|------|-------|
| `dist/archive` | the daemon, x86-64, stripped, built from this tree |
| `dist/libc.so.6` | the exact libc from the appliance image |

Nothing else. No source, no symbols, no crash logs.

## Hints, in increasing order of spoileryness

None. Read the binary.

## Rules of engagement

* One flag, at `/flag` on the appliance.
* The service is single-process per connection and restarts freely; fuzz it as
  hard as you like.
* A shell is not enough on its own — mind who the daemon runs as.

## Setting it up locally

```
docker compose up --build       # serves on 127.0.0.1:1337
```

The image is `ubuntu:22.04` with the system libc, so a local run matches the
remote byte for byte. `dist/libc.so.6` is that same file.
