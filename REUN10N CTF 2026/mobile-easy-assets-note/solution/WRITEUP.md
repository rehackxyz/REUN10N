# Field Note — solution

```
rectf26{4pks_4r3_z1p_f1l3s_w1th_4_d3x}
```

## 1. An APK is a zip

```bash
unzip -l dist/paperdesk-assets.apk
```

```
classes.dex          the compiled code
resources.arsc       compiled resources
AndroidManifest.xml  binary XML
assets/field-note.txt   <- plain text, copied verbatim
META-INF/...         signature
```

`assets/` is the one directory that is not compiled: it is copied into the APK
as-is and read at runtime with `AssetManager.open()`. That makes it the first
place to look in any APK, and the place players find config files, API keys,
bundled HTML and, here, a base64 token.

```bash
unzip -p dist/paperdesk-assets.apk assets/field-note.txt
# token: cmVjdGYyNnt...
echo cmVjdGYyNnt... | base64 -d
rectf26{4pks_4r3_z1p_f1l3s_w1th_4_d3x}
```

## 2. The general workflow

For a real APK the order is:

1. `unzip` and look at the file list (`assets/`, `res/raw/`, `lib/`, `META-INF/`);
2. `strings` the dex and the native libs;
3. `jadx` or `apktool` for code and resources;
4. only then a device or emulator, if you need behaviour.

Note that `res/raw/` behaves like `assets/`, and `AndroidManifest.xml` is binary
XML — `aapt2 dump xmltree` or `apktool` decodes it.

## 3. Why apps ship secrets this way

They should not, but it happens constantly: "the config file is only in the
APK", "nobody will unzip it". The MASTG calls this out explicitly — anything
shipped in the APK is public. Secrets belong on a server; the client gets a
short-lived token.

## 4. Reproducing

```bash
./src/build.sh
python3 solution/solve.py
```

## References

* OWASP MASTG, *Android app structure* and `MASTG-TECH-0005` (extracting the
  APK): <https://mas.owasp.org/MASTG/techniques/android/MASTG-TECH-0005/>
* Android developer docs, `AssetManager` and `assets/`:
  <https://developer.android.com/guide/topics/resources/providing-resources>
* jadx: <https://github.com/skylot/jadx>
* Android security checklist, *APK contents are public*:
  <https://developer.android.com/privacy-and-security/security-tips>
