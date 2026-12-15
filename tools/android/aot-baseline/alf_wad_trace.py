"""Bounded read-only WAD open-event tracer, no /proc children dependency."""
import ctypes
import os
from pathlib import Path
import select
import struct
import sys
import time

IN_OPEN = 0x20
IN_Q_OVERFLOW = 0x4000
IN_ISDIR = 0x40000000
EVENT = struct.Struct("iIII")

def emit(msg):
    print("ALF_WAD_TRACE " + msg, file=sys.stderr, flush=True)

def wad_dirs(game):
    # Overlay view may contain links to original and mod archives. Watch actual
    # parent directories too, since opening a linked file may notify its target.
    result = set()
    for root in (game / "EXEC" / "WAD", game / "dvdroot_ps4" / "EXEC" / "WAD"):
        if not root.is_dir():
            continue
        for directory, _, files in os.walk(root, followlinks=False):
            for name in files:
                if name.lower().endswith(".wad"):
                    path = Path(directory) / name
                    result.add(Path(directory).resolve())
                    result.add(path.resolve().parent)
            if len(result) >= 256:
                return sorted(result)[:256]
        # A directory symlink at PS4_LE is common in a loose overlay.
        sub = root / "PS4_LE"
        if sub.is_dir():
            result.add(sub.resolve())
            for path in sub.iterdir():
                if path.name.lower().endswith(".wad"):
                    result.add(path.resolve().parent)
    return sorted(result)[:256]

def decode(data):
    offset = 0
    while offset + EVENT.size <= len(data):
        wd, mask, cookie, length = EVENT.unpack_from(data, offset)
        offset += EVENT.size
        if offset + length > len(data):
            break
        name = os.fsdecode(data[offset:offset + length].split(b'\0',1)[0])
        offset += length
        yield wd, mask, name

def main(game, parent):
    start = time.monotonic()
    emit("initializing inotify")
    libc = ctypes.CDLL("libc.so", use_errno=True)
    init = libc.inotify_init1
    init.argtypes = [ctypes.c_int]
    init.restype = ctypes.c_int
    add = libc.inotify_add_watch
    add.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_uint32]
    add.restype = ctypes.c_int
    fd = init(os.O_NONBLOCK | os.O_CLOEXEC)
    if fd < 0:
        emit("stop init_errno=" + str(ctypes.get_errno()))
        return
    try:
        watched = {}
        folders = wad_dirs(Path(game))
        emit(f"candidate_dirs={len(folders)}")
        for folder in folders:
            wd = add(fd, os.fsencode(folder), IN_OPEN)
            if wd >= 0:
                watched[wd] = folder
            else:
                emit(f"watch_rejected errno={ctypes.get_errno()}")
        emit(f"start method=inotify watched_dirs={len(watched)} max_seconds=300")
        if not watched:
            emit("stop no_watchable_wad_directories")
            return
        count = 0
        last = {}
        while time.monotonic() - start < 300 and count < 2048:
            try:
                os.kill(parent, 0)
            except OSError:
                break
            if not select.select([fd], [], [], 0.5)[0]:
                continue
            try:
                data = os.read(fd, 65536)
            except BlockingIOError:
                continue
            for wd, mask, name in decode(data):
                if mask & IN_Q_OVERFLOW:
                    emit("queue_overflow")
                if wd not in watched or not mask & IN_OPEN or mask & IN_ISDIR:
                    continue
                if not name.lower().endswith(".wad") or not all(c.isalnum() or c in "._-" for c in name):
                    continue
                elapsed = time.monotonic() - start
                if elapsed - last.get(name, -10) < 0.5:
                    continue
                last[name] = elapsed
                emit(f"t={elapsed:.2f}s wad={name}")
                count += 1
                if count >= 2048:
                    break
        emit(f"stop events={count}")
    finally:
        os.close(fd)

if __name__ == "__main__":
    try:
        if len(sys.argv) == 3 and sys.argv[2].isdigit():
            main(sys.argv[1], int(sys.argv[2]))
    except (OSError, AttributeError, ValueError) as exc:
        emit("stop " + type(exc).__name__)
