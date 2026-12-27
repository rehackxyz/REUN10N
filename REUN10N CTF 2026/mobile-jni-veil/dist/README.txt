Coldstore Veil — handout
========================

  coldstore-veil.apk    the app; the check is native (arm64-v8a)

The library ships at lib/arm64-v8a/libveil.so. It is stripped, it exports only
the JNI entry point, and its comparison table is stored encrypted.
