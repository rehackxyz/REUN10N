# Compiled Checker — solution

```
rectf26{pyc_f1l3s_4r3_just_d4t4}
```

## 1. What a .pyc actually is

A 16-byte header (magic number, flags, then mtime and size of the source) and
then a marshalled code object:

```python
import marshal
blob = open("dist/checker.pyc", "rb").read()
code = marshal.loads(blob[16:])
import dis; dis.dis(code)
```

The magic number ties the file to a Python version — 3.14 here — which is why
the handout says which interpreter it needs. `dis` is in the standard library
and is the right first tool: a decompiler is convenient, not necessary.

## 2. The key is in the constants

The source stored the key XORed with a single byte:

```python
ENC_KEY = b"\x6c\x0d..."
```

so `strings` shows nothing useful, but `dis` shows the `bytes` constant plainly
and the `BINARY_XOR` in `decode()`. Walking `co_consts` (recursively, since the
functions are code objects of their own) and trying every XOR byte gives:

```
[*] bytes constant XOR 0x2b -> 'n0t3b00k_acc3ss'
licence key: valid. flag: rectf26{pyc_f1l3s_4r3_just_d4t4}
```

## 3. Why bytecode is not protection

Bytecode is *more* revealing than source in some ways: it is a flat list of
instructions with every constant spelled out, no comments to distract you, and
standard tools that print it. Python even ships the parser (`marshal`) and the
printer (`dis`) in the standard library, because the format is not a secret.

The general rule from the first rev challenge holds: anything distributed to
the client can be read by the client. If a secret must stay secret, it must not
be in the artifact.

## 4. Reproducing

```bash
./src/build.sh
python3 solution/solve.py
```

## References

* CPython, *The `.pyc` file format* (`importlib/_bootstrap_external.py`):
  <https://github.com/python/cpython/blob/main/Lib/importlib/_bootstrap_external.py>
* `dis` — disassembler for Python bytecode:
  <https://docs.python.org/3/library/dis.html>
* `marshal` — internal object serialisation:
  <https://docs.python.org/3/library/marshal.html>
* Practical Reverse Engineering of Python bytecode, PyCon talk (decompiler
  internals): <https://www.youtube.com/watch?v=0xfCJ6bHrSc>
