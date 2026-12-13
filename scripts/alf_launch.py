#!/usr/bin/env python3
"""Apply the optional ALF CPU mask before exec; all new game threads inherit it."""
import os
import sys
from graphics_options import read_ini


def select_cores(allowed, mode, mask):
    if mode == 'all':
        return set(allowed)
    if mode == 'big':
        return set(allowed) & {4, 5, 6, 7}
    if mode == 'custom':
        try:
            bits = int(mask, 16)
            if not 0 < bits <= 255:
                return set()
            return {cpu for cpu in allowed if cpu < 8 and bits & (1 << cpu)}
        except ValueError:
            return set()
    return set()


def main():
    ini = read_ini(os.environ.get('GOW3_CONFIG', 'gow3.ini'))
    mode = ini.get('alf_cpu_mode', 'custom')
    if ini.get('alf_pin_cores') == '1' and mode != 'auto':
        try:
            allowed = os.sched_getaffinity(0)
            selected = select_cores(allowed, mode, ini.get('alf_cpu_mask', 'ff'))
            if selected:
                os.sched_setaffinity(0, selected)
                print('ALF CPU affinity:', sorted(os.sched_getaffinity(0)), flush=True)
            else:
                print('ALF CPU affinity: no permitted selected cores; using system scheduling', flush=True)
        except (OSError, AttributeError) as error:
            print('ALF CPU affinity unavailable:', error, flush=True)
    else:
        print('ALF CPU affinity: auto', flush=True)
    # Preserve the native loader path and exact arguments used by run-gow3.sh.
    os.execv(sys.argv[1], sys.argv[1:])


if __name__ == '__main__':
    main()
