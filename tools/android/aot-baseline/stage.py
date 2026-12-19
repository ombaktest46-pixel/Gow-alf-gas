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


def patched_gpu(data, gpu, nm):
    """Only the Snapdragon GPU changes. Preserve every other runtime member."""
    import gzip
    import subprocess
    import tempfile
    name = "gow3port/arm64/lib/libgow3gpu.so"
    if gpu[:5] != b"\x7fELF\x02" or gpu[18:20] != b"\xb7\x00":
        raise ValueError("Replacement GPU is not ARM64 ELF")
    with tarfile.open(fileobj=io.BytesIO(data["assets/runtime.payload"]), mode="r:gz") as old:
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            def symbols(content, filename, flag):
                path = tmp / filename
                path.write_bytes(content)
                lines = subprocess.check_output([str(nm), "-D", "--format=posix", flag, str(path)], text=True)
                return {line.split()[0] for line in lines.splitlines() if line.strip()}
            original = symbols(old.extractfile(name).read(), "old.so", "--defined-only")
            replacement = symbols(gpu, "new.so", "--defined-only")
            imports = set()
            for path in ("gow3port/arm64/bin/gow3-probe",
                         "gow3port/arm64/lib/libgow3cpu.so",
                         "gow3port/arm64/lib/libgow3present.so",
                         "gow3port/arm64/lib/libbloodframe.so"):
                imports |= symbols(old.extractfile(path).read(), Path(path).name, "--undefined-only")
            if (imports & original) - replacement:
                raise ValueError("New GPU lacks required runtime exports")
        result = io.BytesIO()
        with gzip.GzipFile(fileobj=result, mode="wb", mtime=0) as compressed:
            with tarfile.open(fileobj=compressed, mode="w") as new:
                count = 0
                for member in old.getmembers():
                    if member.name == name:
                        if not member.isfile():
                            raise ValueError("GPU member not a file")
                        member.size = len(gpu)
                        new.addfile(member, io.BytesIO(gpu))
                        count += 1
                    else:
                        new.addfile(member, old.extractfile(member) if member.isfile() else None)
                if count != 1:
                    raise ValueError("Expected one Snapdragon GPU member")
    data["assets/runtime.payload"] = result.getvalue()
    data["assets/runtime.sha256"] = (sha(result.getvalue()) + "\n").encode()
    return data



def patched_fx(data, script):
    """Add the opt-in FX overlay to Snapdragon's existing mod loader only."""
    import gzip
    name = "gow3port/scripts/mods.py"
    added = "gow3port/scripts/alf_fx.py"
    anchor = b"    print(build_overlay(args.game, args.out, layers))"
    insertion = (b"    if args.enabled == '1':\n"
                 b"        from alf_fx import extend_layers\n"
                 b"        layers = extend_layers(args.game, args.out, layers, child=child,\n"
                 b"                               mod_files=mod_files, game_path=game_path)\n")
    result = io.BytesIO()
    with tarfile.open(fileobj=io.BytesIO(data["assets/runtime.payload"]), mode="r:gz") as old:
        members = old.getmembers()
        if any(m.name == added for m in members):
            raise ValueError("FX script already present")
        if sum(m.name == name for m in members) != 1:
            raise ValueError("Expected one mod loader in pinned runtime")
        with gzip.GzipFile(fileobj=result, mode="wb", mtime=0) as compressed:
            with tarfile.open(fileobj=compressed, mode="w") as new:
                for member in members:
                    content = old.extractfile(member) if member.isfile() else None
                    if member.name == name:
                        if content is None:
                            raise ValueError("Mod loader is not a regular file")
                        original = content.read()
                        if original.count(anchor) != 1:
                            raise ValueError("Unexpected pinned mod loader anchor")
                        content = original.replace(anchor, insertion + anchor)
                        marker = b"        return overlay\n"
                        if content.count(marker) != 1:
                            raise ValueError("Unexpected overlay return")
                        content = content.replace(marker, b"        print('ALF_WAD_MOUNT count=' + str(sum(key.endswith('.wad') for key in owners)), file=sys.stderr, flush=True)\n" + marker)
                        compile(content, name, "exec")
                        member.size = len(content)
                        content = io.BytesIO(content)
                    new.addfile(member, content)
                compile(script, added, "exec")
                extra = tarfile.TarInfo(added)
                extra.mode = 0o644
                extra.size = len(script)
                new.addfile(extra, io.BytesIO(script))
    data["assets/runtime.payload"] = result.getvalue()
    data["assets/runtime.sha256"] = (sha(result.getvalue()) + "\n").encode()
    return data

def patched_trace(data, script):
    """Add optional read-only WAD tracing to the runner."""
    import gzip
    name = "gow3port/run-bionic.sh"
    added = "gow3port/scripts/alf_wad_trace.py"
    anchor = b'"$probe" "$@" --content-profile "$out/content.bin"'
    insertion = (b'export GOW3_ASYNC_SHADERS=0\n'
                 b'echo "ALF51_EFFECTIVE texture=${ALF51_TEXTURE:-unset} clamp=${ALF4_MIP:-0} absolute=${ALF5_ABSOLUTE:-0} legacy=${GOW3_ALF_VERY_LOW_TEXTURE:-0}"\n'
                 b'echo "ALF_V51 launch async=$GOW3_ASYNC_SHADERS trace=$(setting alf_wad_trace) submit=$(setting alf_limit_submissions)"\n'
                 b'echo "ALF_CPU requested_mask=\x24{GOW3_ALF_CPU_MASK:-auto}"\n'
                 b'echo "ALF_CPU role_balance=\x24{GOW3_ALF_ROLE_SPLIT:-0} cpu_batch=\x24{GOW3_ALF_CPU_BATCH:-0} gc_accounting=\x24{GOW3_ALF_GC_ACCOUNTING:-0}"\n'
                 b'case "' + b'$' + b'{GOW3_ALF_CPU_MASK:-}" in\n'
                 b'  [0-9a-f]|[0-9a-f][0-9a-f])\n'
                 b'    /system/bin/taskset -p "$GOW3_ALF_CPU_MASK" "$$" || echo "ALF_CPU final affinity rejected"\n'
                 b'    /system/bin/grep "^Cpus_allowed_list:" /proc/$$/status || true ;;\n'
                 b'esac\n'
                 b'if [ "$(setting alf_wad_trace)" = 1 ]; then\n'
                 b'    echo "ALF_WAD_TRACE requested at runner"\n'
                 b'    echo "ALF_WAD_TRACE using engine WAD_STATS; no Python watcher"\n'
                 b'else\n'
                 b'    echo "ALF_WAD_TRACE disabled at runner"\n'
                 b'fi\n')
    result = io.BytesIO()
    with tarfile.open(fileobj=io.BytesIO(data["assets/runtime.payload"]), mode="r:gz") as old:
        members = old.getmembers()
        if any(m.name == added for m in members):
            raise ValueError("FX script already present")
        if sum(m.name == name for m in members) != 1:
            raise ValueError("Expected one mod loader in pinned runtime")
        with gzip.GzipFile(fileobj=result, mode="wb", mtime=0) as compressed:
            with tarfile.open(fileobj=compressed, mode="w") as new:
                for member in members:
                    content = old.extractfile(member) if member.isfile() else None
                    if member.name == "gow3port/scripts/launch_env.py":
                        source = content.read().decode()
                        gate = (Path(__file__).resolve().parents[1] / "no_msaa/gate.py").read_text()
                        point = "    identity_check = patch_profile_status(game)"
                        if source.count(point) != 1:
                            raise ValueError("Unexpected MSAA gate location")
                        source = source.replace(point, point + """
    msaa_env, ini['patch_msaa_1x'] = msaa_plan(identity_check, ini.get('alf_msaa', '2'))
    updates.update(msaa_env)
""")
                        marker = "def main(argv):"
                        if source.count(marker) != 1:
                            raise ValueError("Expected one launcher entry")
                        source = source.replace(marker, gate + "\n" + marker)
                        compile(source, member.name, "exec")
                        payload = source.encode()
                        member.size = len(payload)
                        content = io.BytesIO(payload)
                    if member.name == name:
                        if content is None:
                            raise ValueError("Mod loader is not a regular file")
                        original = content.read()
                        if original.count(anchor) != 1:
                            raise ValueError("Unexpected pinned mod loader anchor")
                        # Apply after launch-env rollback, before integrity log and native startup.
                        env_anchor = b'eval "$launch_env"'
                        if original.count(env_anchor) != 1:
                            raise ValueError("Unexpected launch environment anchor")
                        safety = (b'\nexport GOW3_STALE_READBACK=0 GOW3_ASYNC_SHADERS=0 GOW3_DEFERRED_READBACK=1\n'
                                  b'export GOW3_TEXTURE_HELPER=0 GOW3_GPU_PROFILE=0 ALF59_SUBMIT_THROUGHPUT=0\n'
                                  b'export GOW3_ALF_SUBMIT_LIMIT=1 GOW3_VK_POLL_EACH_SUBMIT=0 GOW3_ALF81_TRACE=1\n'
                                  b'export GOW3_ALF_CPU_BATCH=1 GOW3_ALF_GC_ACCOUNTING=1 GOW3_ALF_GC_WAIT_FILTER=1\n'
                                  b'echo "ALF61_EFFECTIVE cpu_batch=1 gc_accounting=1 gc_wait_filter=1"\n'
                                  b'unset GOW3_PERF_DIAG GOW3_FRAME_STATS\n'
                                  b'echo "ALF60_EFFECTIVE stale=0 deferred=1 async=0 helper=0 gpu_profile=0 throughput=0 submit_cap=4 detail_diag=0 queue=${ALF82_QUEUE:-auto} low=${ALF82_LOW:-0}"\n'
                                  b'echo "ALF56_EFFECTIVE stale=$GOW3_STALE_READBACK deferred=$GOW3_DEFERRED_READBACK async=$GOW3_ASYNC_SHADERS"\n')
                        original = original.replace(env_anchor, env_anchor + safety)
                        content = original.replace(anchor, insertion + anchor)
                        member.size = len(content)
                        content = io.BytesIO(content)
                    new.addfile(member, content)
                compile(script, added, "exec")
                extra = tarfile.TarInfo(added)
                extra.mode = 0o644
                extra.size = len(script)
                new.addfile(extra, io.BytesIO(script))
    data["assets/runtime.payload"] = result.getvalue()
    data["assets/runtime.sha256"] = (sha(result.getvalue()) + "\n").encode()
    return data

def main():
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["stage", "verify"])
    p.add_argument("baseline", type=Path)
    p.add_argument("target", type=Path)
    p.add_argument("--gpu", type=Path)
    p.add_argument("--llvm-nm", type=Path)
    p.add_argument("--fx", type=Path)
    p.add_argument("--trace", type=Path)
    a = p.parse_args()
    if bool(a.gpu) != bool(a.llvm_nm):
        p.error("--gpu and --llvm-nm must be used together")
    with a.baseline.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != BASE_SHA:
            raise ValueError("Upstream APK SHA mismatch")
    data = entries(a.baseline)
    validate(data)
    if a.gpu:
        data = patched_gpu(data, a.gpu.read_bytes(), a.llvm_nm)
        validate(data)
    if a.fx:
        data = patched_fx(data, a.fx.read_bytes())
        validate(data)
    if a.trace:
        data = patched_trace(data, a.trace.read_bytes())
        validate(data)
    if a.mode == "verify":
        actual = entries(a.target)
        if any(actual.get(n) != b for n,b in data.items()):
            raise ValueError("Rebuilt APK changed upstream runtime/assets/native libraries")
        if set(n for n in actual if n.startswith("lib/")) != set(n for n in data if n.startswith("lib/")):
            raise ValueError("Unexpected native library")
        print("Verified expected AOT payload and native libraries; no unapproved runtime changes")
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
