# Cold Archive — solution

```
rectf26{h34p_f50p_1s_n0_m4tch_f0r_4_c0ld_4rch1v3}
```

## 1. Reading the daemon

The menu is `ingest / inspect / amend / purge / quit`. Slot state (`0 = empty`,
`1 = live`, `2 = purged`) is tracked per blob, and the audit trail is one line:

```c
case 4:
    free(archive[i].data);      /* the blob goes away ... */
    archive[i].state = 2;       /* ... but the pointer and length stay */
```

Nothing ever clears `archive[i].data` or `archive[i].len`, and both `inspect`
and `amend` only refuse `state == 0`. A purged slot therefore stays readable
and writable: a textbook use-after-free with a free chunk we control.

`ingest` only reuses slots whose state is `0`, so purged slots are never
handed out again — every index is stable, which makes the exploit deterministic.

Mitigations: full RELRO, `-fstack-protector-strong`, NX, PIE, glibc 2.35.

## 2. Two leaks from the unsorted bin

Two blobs above the tcache limit (`0x4f0` requests, `0x500` chunks) land in the
unsorted bin when purged, and a freed chunk's first sixteen bytes become
`fd`/`bk`. They must not be adjacent or `free()` consolidates them backwards
and the second chunk keeps its old contents, so I park a guard chunk between
them:

```
A(0x500) Q(0x30) S(0x30) R(0x30) G(0x500) H(0x30)
```

Purging `A` then `G` and inspecting `A` gives

* `A->fd` = `main_arena + 0x60` → libc base (offset confirmed against the
  shipped libc with `solution/dev/probe_arena.c`),
* `A->bk` = `G`'s chunk header → the whole heap layout, because the run is
  contiguous: `S = G - 0x60`, `R = G - 0x30`, `G + 0x10 = G`'s user pointer.

Note the bin stores *chunk* pointers, so the fake FILE address is the leak
`+ 0x10`; forgetting that offset is the bug that costs an hour.

## 3. Poisoning the tcache

`S` and `R` are freed next. Their neighbours are live, so they go straight to
the `0x30` tcache. Two entries are needed — `tcache_get` decrements the count,
so with a single free the second `malloc` never follows `->next`. The head is
`R` (freed last), and the UAF `amend` rewrites its `->next` with the
safe-linking encoding of `_IO_list_all`:

```
next = target ^ (r_user >> 12)
```

`_IO_list_all` is 16-byte aligned, which matters: glibc 2.35's `tcache_get`
aborts on `!aligned_OK(e)`.

Two `ingest(0x20)` calls then return `R` and `_IO_list_all` in turn; the second
one writes `p64(fake_file)` over the list head.

## 4. House of apple 2

`__free_hook` is gone since 2.34, so the chain has to live in libio. A fake
`_IO_FILE_plus` is written into `G`'s chunk (the first `0x2f0` request after
the frees lands exactly there):

| offset | field | value |
|--------|-------|-------|
| `0x00` | `_flags` | `" sh\0"` = `0x00687320` (no `_IO_NO_WRITES`, no `_IO_UNBUFFERED`, no `_IO_CURRENTLY_PUTTING`) — and simultaneously the command string |
| `0x20` | `_IO_write_base` | `0` |
| `0x28` | `_IO_write_ptr` | `1` (must be `> write_base`) |
| `0x68` | `_chain` | `0`, ends the walk |
| `0x88` | `_lock` | zeroed scratch inside the chunk |
| `0xa0` | `_wide_data` | `W` |
| `0xc0` | `_mode` | `0` → the narrow overflow condition |
| `0xd8` | `vtable` | `_IO_wfile_jumps` |
| `W+0x30` | `_IO_buf_base` | `0` → `_IO_wdoallocbuf` allocates |
| `W+0xe0` | `_wide_vtable` | `V` |
| `V+0x68` | `__doallocate` | `system` |

`quit` returns from `main`, `exit()` runs `_IO_cleanup` →
`_IO_flush_all_lockp(0)` → our FILE passes the flush condition →
`_IO_OVERFLOW` = `_IO_wfile_overflow` → `_IO_wdoallocbuf` → `_IO_WDOALLOCATE`,
which calls `[W+0xe0]+0x68` with `rdi` still pointing at the FILE. `system` gets
`" sh"`, a shell opens on the socket, and `/flag` follows.

Two details that bite:

* the vtable pointer sits at `0xd8` (`sizeof(struct _IO_FILE) == 0xd8`), not
  `0xd0` — `solution/dev/probe_offsets.c` measures it and
  `solution/dev/fsop_test.c` proves the recipe against the real libc;
* `_IO_list_all` is at `0x21b680` and `_IO_2_1_stderr_` starts at `0x21b6a0`, so
  the 0x20-byte arbitrary write must stay inside that gap. It does.

The daemon runs as `nobody` and `/flag` is `0400 nobody`, so the shell can read
it directly.

## 5. Running it

```bash
docker compose up -d --build
python3 solution/solve.py --host 127.0.0.1 --port 1337
./solution/run.sh          # or: up, solve, tear down
```

`solve.py` is deterministic: no brute force, no offsets to guess beyond the
libc ones, and it works on every run under ASLR (verified repeatedly).

## References

* House of apple 2, the FSOP chain used here:
  <https://n1ght-w0lf.github.io/binary%20exploitation/house-of-apple-2/> and
  <https://www.roderickchan.cn/2023-02-27-house-of-apple-2/>
* "Reviving House of Apple" — why `_IO_wfile_jumps` + `_wide_data` is the
  reliable `exit()` path on modern glibc:
  <https://www.willsroot.io/2022/08/reviving-house-of-apple.html>
* glibc 2.34 removed `__free_hook` / `__malloc_hook`, which is what forces a
  libio chain: <https://sourceware.org/pipermail/libc-alpha/2021-August/129718.html>
* Safe-linking and the `ptr ^ (chunk >> 12)` tcache encoding:
  <https://research.checkpoint.com/2020/safe-linking-eliminating-a-20-year-old-malloc-exploit-primitive/>
* glibc malloc internals, unsorted bin and `main_arena` leaks:
  <https://sourceware.org/glibc/wiki/MallocInternals>
* A real-world use-after-free exploited the same way from a freed object with a
  live pointer (CVE-2019-2215, Project Zero):
  <https://googleprojectzero.blogspot.com/2019/11/bad-binder-android-in-wild-exploit.html>
