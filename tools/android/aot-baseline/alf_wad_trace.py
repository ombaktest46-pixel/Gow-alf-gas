"""Read-only, bounded sampling of the game runner's own child descriptors."""
import os
from pathlib import Path
import sys
import time

def emit(msg):
    print("ALF_WAD_TRACE " + msg, file=sys.stderr, flush=True)

def main(pid):
    parent = Path("/proc") / str(pid)
    start = time.monotonic()
    previous = set()
    seen = False
    count = 0
    emit("start interval_ms=750 max_seconds=300")
    while time.monotonic() - start < 300 and count < 2048:
        elapsed = time.monotonic() - start
        try:
            pids = (parent / "task" / parent.name / "children").read_text().split()
        except OSError as exc:
            emit("stop children_unavailable=" + type(exc).__name__)
            return
        names = set()
        active = False
        for p in pids:
            if not p.isdigit() or int(p) == os.getpid():
                continue
            proc = Path("/proc") / p
            try:
                if (proc / "comm").read_text().strip() != "gow3-probe":
                    continue
                active = True
                for fd in (proc / "fd").iterdir():
                    try:
                        name = os.path.basename(os.readlink(fd))
                        if name.lower().endswith(".wad") and all(c.isalnum() or c in "._-" for c in name):
                            names.add(name)
                    except FileNotFoundError:
                        continue
            except PermissionError:
                emit("stop descriptor_access_denied")
                return
            except OSError:
                continue
        if active:
            seen = True
        elif seen or elapsed > 15:
            break
        for name in sorted(names - previous):
            emit(f"t={elapsed:.2f}s wad={name}")
            count += 1
        previous = names
        time.sleep(0.75)
    emit(f"stop events={count} probe_seen={int(seen)}")

if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1].isdigit():
        main(int(sys.argv[1]))
