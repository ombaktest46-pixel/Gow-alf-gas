# ALF V8.0 native overhaul — implementation checkpoint

Baseline: alf-core-v7.0 at f3aac63fc468bba08d0ff791b541a388756cb1d1. Keep this baseline intact.
Initial patch: preserve complete Vulkan driver-cache checkpoints; retry boundedly on VK_INCOMPLETE, and report an actual successful restore separately from an empty-cache fallback.

## Evidence from the 17 December 12:27 device log
- Background warm-up completed 103/103 pipelines in 1.44 seconds.
- Driver cache loaded 25,053 bytes and later saved 4,681,445 bytes in slot 0.
- Pipeline binary extension counters are all zero; this is not proof of ordinary driver-cache misses.
- Keep the 424p/60 FPS/async OFF baseline, the same driver, saves, and cache for paired combat tests.

## Remaining implementation (not yet done)
1. Inspect shader and pipeline key persistence and identify combat first-use misses; reuse exact keys and prioritize verified combat hints during warm-up. Record hits/misses separately for shader modules, in-memory pipelines, driver cache and optional binary extension.
2. Review asynchronous capture/build/publish lifetimes and the missing-pipeline draw path before enabling async; retain synchronous correctness fallback and bound the work queue. Never silently skip essential draws.
3. Profile GpuComm and submission/readback waits; use the existing heterogeneous CPU affinity policy and measured queue pressure. Do not bypass Android thermal constraints.
4. Inspect texture cache eviction and 2x MSAA compatibility; retain original guest semantics and only use 1x when safe.
5. Preserve ARM64 AOT, custom Turnip, WAD overlays and saves. Use C++/Vulkan and existing Rust FFI only for measured hotspots. Add host and Android regressions, then build signed APK through the existing CI workflow.
6. Compare cold and warm runs of the same combat scene, reporting p50/p95/p99 frame time, max stall, compilation count/time, queue gaps, rendering correctness and crash count. Do not claim a measured speedup until device testing.

Initial checkpoint is unbuilt and does not constitute a complete V8.0 release.
