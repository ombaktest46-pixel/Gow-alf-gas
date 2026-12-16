# ARM64 experiments

Run from the repository root on ARM64 Linux with GCC, Rust and util-linux.

```sh
bash tools/android/rust-perf/check.sh
g++ -O3 -std=c++20 -Igpu/shim tests/bench_alf_neon.cpp -o /tmp/neon
taskset -c 7 /tmp/neon
g++ -O3 -pthread -std=c++20 -Igpu/shadps4 tests/bench_alf_queue.cpp -o /tmp/cppq
rustc --edition 2021 -O tools/android/rust-perf/bench_queue.rs -o /tmp/rsq
for mask in 0-7 4-7 4-6 0-3; do
    taskset -c "$mask" /tmp/cppq
    taskset -c "$mask" /tmp/rsq
done
```

Use only masks allowed by Android. PRoot on SM8250 with 4 cores at 1.8 GHz,
3 at 2.42 and 1 at 3.19 gave these five-run medians. Timing includes PRoot
system call overhead. No gameplay or GPU work was included.

| 300 sorted samples | ns per reduction |
| --- | ---: |
| GCC 14 -O3 | 324 |
| Rust 1.85 via C ABI | 387 |
| GCC LTO | 342 |
| GCC PGO trained on this workload | 326 |
| GCC without tree vectorization | 339 |
| GCC on CPU 7 | 325 |
| Explicit NEON on CPU 7 | 178 |

NEON changes summation order. Its saving once per five seconds of diagnostic
logging is too small to justify a separate production implementation.
The APK builds the Rust object with ALF_RUST_STATS=ON on the hybrid branch.
Set GOW3_FRAME_STATS=1 and GOW3_RUST_STATS=1 in the native process environment
to use it. Omit the latter to use C++. Invalid numeric summaries fall back
to C++. A native crash cannot be recovered by this check.

| Mask | C++ ns/job | Rust ns/job |
| --- | ---: | ---: |
| 0-7 | 45602 | 171288 |
| 4-7 | 15587 | 46889 |
| 4-6 | 18821 | 49257 |
| 0-3 | 35388 | 212146 |

Two workers, 64 queued jobs maximum, priority every eighth job, 20,000 jobs.
Rust preallocates two queues and stores timestamps directly. C++ runs the
real compiler queue with callbacks. These measure different implementations
and cannot isolate language cost. Keep Android scheduling until sustained
frame measurements include competing FEX and Vulkan threads.

For device trials use identical saves, inputs and driver. Compare three
cold and three warm runs at each cap, including a boss, particles and
crowded combat. Capture frame median, p95, p99, compile time, queue waits,
RSS and thermal state. Compare at the same cap and verify UI and scene
mips visually. Keep async shaders disabled.
