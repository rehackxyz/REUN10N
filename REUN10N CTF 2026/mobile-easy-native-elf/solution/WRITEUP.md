# Native Check — solution

```
rectf26{n4t1v3_l1b5_tr4v3l_w1th_th3_4pk}
```

## 1. Native code ships inside the APK

```
[*] native libraries: ['lib/arm64-v8a/libpapercheck.so']
[*] marker at 0x8b8 in .rodata
[*] 40 bytes XOR 0x5a -> rectf26{n4t1v3_l1b5_tr4v3l_w1th_th3_4pk}
```

`unzip` the `.so`, treat it as the ELF it is, and look at `.rodata`. The marker
`PDNATIVE1` is immediately followed by the blob.

## 2. Why "it is in C" changes nothing

The library has to run on the user's device, so it has to be in the APK, so it
is a file the user can read. Native code hides *logic* from casual readers
better than DEX does, but:

* constants are still constants, in a section you can find with `readelf -x`;
* the JNI boundary is a visible list of exported functions
  (`Java_..._check`), which tells you exactly what to hook;
* on a rooted device or with `frida`, the decoded value can be read from memory
  at runtime anyway.

The honest summary: native code raises the effort, and is worth doing against
casual tampering, but it is not a secrecy boundary.

## 3. Cross-checking on a device

```bash
adb shell pm path com.paperdesk.nativechecks     # path to base.apk
adb pull <path> base.apk && unzip -o base.apk -d out
frida -U -f com.paperdesk.nativechecks -l hook.js  # hook the JNI call
```

Neither is needed here — a laptop and `unzip` are enough.

## 4. Reproducing

```bash
./src/build.sh          # builds libpapercheck.so and signs the APK
python3 solution/solve.py
```

## References

* Android NDK docs, *JNI tips* and library packaging:
  <https://developer.android.com/training/articles/perf-jni>
* OWASP MASTG, *MASTG-TECH-0011* (native library analysis with Ghidra):
  <https://mas.owasp.org/MASTG/techniques/android/MASTG-TECH-0011/>
* Frida: <https://frida.re/docs/android/>
* ELF format, sections and `.rodata`:
  <https://refspecs.linuxfoundation.org/elf/gabi4+/ch4.sheader.html>
