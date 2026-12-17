"""Apply after V5.8. All changes target the pinned build trees."""
from pathlib import Path
import sys

mode, root = sys.argv[1], Path(sys.argv[2])

def edit(path, old, new):
    text = path.read_text()
    if text.count(old) != 1:
        raise ValueError(f"{path}: unexpected anchor {old}")
    path.write_text(text.replace(old, new))

if mode == "launcher":
    java = root / "android-launcher/app/src/main/java"
    home = java / "com/gow3/android/feature/home/HomeScreen.kt"
    home.write_text(home.read_text().replace("V5.8", "V5.9"))
    edit(home, '"async_shaders" to "0").filterKeys',
         '"async_shaders" to "0", "stale_readback" to "0", "deferred_readback" to "1").filterKeys')
    edit(home, 'iniValues["stale_readback"] != "0"', 'iniValues["stale_readback"] == "1"')
    game = java / "ro/cobrabm/fexdroid/GameActivity.java"
    edit(game, 'if (!"0".equals(setting("alf_smart_readback")))',
         '''android.util.Log.i("GoW3", "ALF59 settings smart="+setting("alf_smart_readback")+
                    " deferred="+setting("deferred_readback")+" stale="+setting("stale_readback")+
                    " msaa_patch="+setting("patch_msaa_1x")+" async="+setting("async_shaders"));
                if (!"0".equals(setting("alf_smart_readback")))''')
    sys.exit(0)

assert mode == "native"
base = root / "gpu/shadps4/video_core"
vk = base / "renderer_vulkan"
tex = base / "texture_cache"
queue = tex / "readback_queue.h"
edit(queue, '''        std::uint64_t tick = 0;
        for (const auto& entry : entries) {
            if (entry.valid && entry.watched && Overlaps(entry, address, size, exact)) tick = entry.tick;
        }
        return tick;''', '''        // The original scan returned the last matching entry, even on shared pages.
        for (auto it = entries.rbegin(); it != entries.rend(); ++it) {
            if (it->valid && it->watched && Overlaps(*it, address, size, exact)) return it->tick;
        }
        return 0;''')

scheduler = vk / "vk_scheduler.h"
anchor = "    [[nodiscard]] bool IsFree(u64 tick) noexcept {"
edit(scheduler, anchor, '''    [[nodiscard]] u64 AlfCompleted() noexcept {
        return work_semaphore.KnownGpuTick();
    }

''' + anchor)

cache = tex / "texture_cache.cpp"
cache.write_text('#include "../renderer_vulkan/wait_stats.h"\n' + cache.read_text())
edit(cache, '''    pending_readbacks.Retire([this](u64 tick) {
        // A recording tick cannot complete before it has been submitted.
        return tick < scheduler.CurrentTick() && scheduler.IsFree(tick);''',
     '''    // Snapshot once per drain. A later completion is left for the next drain.
    // Demand waits run before retirement and must always publish their tick.
    pending_readbacks.Retire([this, completed = scheduler.AlfCompleted(), polled = false](u64 tick) mutable {
        if (tick <= completed) return true;
        if (polled || tick >= scheduler.CurrentTick()) return false;
        polled = true;
        if (!scheduler.IsFree(tick)) return false;
        completed = scheduler.AlfCompleted();
        return true;''')
edit(cache, '            waited = !scheduler.IsFree(tick);',
     '''            // No driver query can complete a command buffer still being recorded.
            const bool recording = tick >= scheduler.CurrentTick();
            // Semaphore::Wait refreshes once on a cache miss. Avoid a second ioctl here.
            waited = tick > scheduler.AlfCompleted();''')
edit(cache, '            const auto start = diag ? std::chrono::steady_clock::now()\n                                    : std::chrono::steady_clock::time_point{};',
     '            const auto start = (diag || waited) ? std::chrono::steady_clock::now()\n                                    : std::chrono::steady_clock::time_point{};')
edit(cache, '''            if (waited) scheduler.Wait(tick);
            if (diag) {''', '''            if (waited) scheduler.Wait(tick);
            if (diag || waited) {''')
edit(cache, '''            RetireReadbacks();
        }
        if (diag) readback_sources''', '''            RetireReadbacks();
            if (waited) alf59::record(wait_ns, recording, deferred_readbacks, stale_readbacks);
        }
        if (diag) readback_sources''')
stats = vk / "wait_stats.h"
with stats.open("a") as out:
    out.write(r'''
namespace alf59 {
inline void record(uint64_t ns, bool flush, bool deferred, bool stale) {
    static thread_local uint32_t samples[256];
    static thread_local unsigned count, flushes;
    samples[count++] = std::min<uint64_t>(ns / 1000, UINT32_MAX);
    flushes += flush;
    // First actual demand wait proves the ABI before the first full window.
    static thread_local bool first = true;
    if (!first && count < 256) return;
    // Cross-check the ABI once per thread. A mismatch disables FFI for this thread.
#ifdef ALF_RUST
    static thread_local bool verified = false;
    if (first) verified = alf_wait_stats(samples) == alf58::cpp_stats(samples);
    const auto stats = verified ? alf_wait_stats(samples) : alf58::cpp_stats(samples);
    const char* backend = verified ? "rust" : "cpp-fallback";
#else
    const auto stats = alf58::cpp_stats(samples);
    const char* backend = "cpp";
#endif
#ifdef __aarch64__
    const char* simd = "neon";
#else
    const char* simd = "scalar";
#endif
    std::fprintf(stderr, "ALF80 readback backend=%s cpp=%s n=%u flush=%u peak_us=%u ge1ms=%u deferred=%d stale=%d\n",
        backend, simd, count, flushes, unsigned(stats >> 32), unsigned(stats), deferred, stale);
    first = false;
    if (count == 256) count = flushes = 0;
}
}
''')
# Avoid clearing and copying unused bytes of the 256-byte render target key.
raster = vk / "vk_rasterizer.cpp"
edit(raster, "    std::array<u8, 256> key{};",
     "    constexpr size_t bytes = (sizeof(Parts) + ...);\n    std::array<u8, (bytes + 7) & ~size_t{7}> key{};")
for dst in ("memo", "last"):
    edit(raster, f"        {dst}.key = key;", f"        std::memcpy({dst}.key.data(), key.data(), bytes);")
edit(raster, 'if (memo.generation == generation && memo.key_size == key_size &&',
     'if (memo_enabled && memo.generation == generation && memo.key_size == key_size &&')
edit(raster, 'key_size) == 0 && memo_enabled)', 'key_size) == 0)')
pipeline = vk / "vk_graphics_pipeline.cpp"
anchor = "    ub2_host_samples = static_cast<u32>(sdata.multisampling.rasterizationSamples);"
edit(pipeline, anchor, anchor + r'''
    if (key.num_samples > 1) {
        static thread_local unsigned reports = 0;
        if (reports++ < 8)
            std::fprintf(stderr, "ALF59 MSAA pipeline guest=%u depth=%u host=%u\n",
                         unsigned(key.num_samples), unsigned(key.depth_samples), unsigned(ub2_host_samples));
    }''')
pipeline.write_text('#include <cstdio>\n' + pipeline.read_text())

# A synchronous readback wakes GpuComm only after releasing the queue mutex.
edit(base / "amdgpu/liverpool.h", """                ++num_commands;
                submit_cv.notify_one();
            }
            sem.acquire();""", """                ++num_commands;
            }
            submit_cv.notify_one();
            sem.acquire();""")
