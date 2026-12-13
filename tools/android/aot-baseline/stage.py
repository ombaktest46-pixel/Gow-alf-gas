"""Stage a SHA-pinned, coherent upstream AOT runtime; never mix with the old FEX ABI."""
import argparse
import hashlib
import io
import tarfile
import zipfile
from pathlib import Path, PurePosixPath

BASE_SHA = "69d5bbcbdc41663a98ecfb5cc0dc081742f1a26263fad6692ce0a51d666bea2a"

def sha(data):
    return hashlib.sha256(data).hexdigest()

def entries(apk):
    with zipfile.ZipFile(apk) as z:
        result = {}
        for n in z.namelist():
            if n.endswith("/") or n.startswith("assets/dexopt/"):
                continue
            if not (n.startswith("assets/") or n.startswith("lib/arm64-v8a/")):
                continue
            p = PurePosixPath(n)
            if ".." in p.parts or n in result:
                raise ValueError(f"Unsafe or duplicate APK member: {n}")
            result[n] = z.read(n)
        return result

def validate(data):
    compiler = data["lib/arm64-v8a/libbbrecomp.so"]
    if compiler[:5] != b"\x7fELF\x02" or compiler[18:20] != b"\xb7\x00":
        raise ValueError("Compiler is not ARM64 ELF")
    for prefix in ("assets/runtime", "assets/runtime.mali"):
        payload = data[prefix + ".payload"]
        if sha(payload) != data[prefix + ".sha256"].decode().strip():
            raise ValueError("Payload SHA mismatch: " + prefix)
        with tarfile.open(fileobj=io.BytesIO(payload), mode="r:gz") as t:
            p = "gow3port/arm64/aot/bin/libbbrecomp.so"
            if not t.getmember(p).mode & 0o111:
                raise ValueError("Compiler not executable")
            if t.extractfile(p).read() != compiler:
                raise ValueError("JNI and payload compiler mismatch")
            t.getmember("gow3port/scripts/aot_local.py")
            t.getmember("gow3port/arm64/lib/libbbcpu.so")
            if "aot-compile" not in t.extractfile("gow3port/run-bionic.sh").read().decode():
                raise ValueError("Compile-only entry missing")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["stage", "verify"])
    p.add_argument("baseline", type=Path)
    p.add_argument("target", type=Path)
    a = p.parse_args()
    with a.baseline.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != BASE_SHA:
            raise ValueError("Upstream APK SHA mismatch")
    data = entries(a.baseline)
    validate(data)
    if a.mode == "verify":
        actual = entries(a.target)
        if any(actual.get(n) != b for n,b in data.items()):
            raise ValueError("Rebuilt APK changed upstream runtime/assets/native libraries")
        if set(n for n in actual if n.startswith("lib/")) != set(n for n in data if n.startswith("lib/")):
            raise ValueError("Unexpected native library")
        print("AOT payload and native libraries identical to pinned upstream release")
        return
    for n,b in data.items():
        if n.startswith("assets/"):
            dest = a.target / "out/android-release" / n
        else:
            dest = a.target / "out/bionic/apk-jni" / n.removeprefix("lib/")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(b)
    print("Staged verified ARM64 compiler, both native runtimes and upstream assets")

if __name__ == "__main__":
    main()
