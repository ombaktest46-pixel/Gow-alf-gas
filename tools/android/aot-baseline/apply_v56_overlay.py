"""Alf V5.6: consistent memory budget snapshot and opt-in GC wait filtering."""
from pathlib import Path
import subprocess
import sys

mode, root = sys.argv[1], Path(sys.argv[2])
subprocess.run([sys.executable, str(Path(__file__).with_name("apply_v55_overlay.py")), mode, str(root)], check=True)

def replace(path, before, after):
    text = path.read_text()
    if text.count(before) != 1:
        raise ValueError(f"Missing/ambiguous V5.6 anchor: {path}: {before[:120]}")
    path.write_text(text.replace(before, after))

if mode == "native":
    replace(root / "gpu/shadps4/video_core/renderer_vulkan/vk_instance.h", "    [[nodiscard]] u64 GetDeviceMemoryUsage() const;", "    [[nodiscard]] u64 GetDeviceMemoryUsage(u64* current_budget = nullptr) const;")
    replace(root / "gpu/shadps4/video_core/renderer_vulkan/vk_instance.cpp", "u64 Instance::GetDeviceMemoryUsage() const {", "u64 Instance::GetDeviceMemoryUsage(u64* current_budget) const {")
    replace(root / "gpu/shadps4/video_core/renderer_vulkan/vk_instance.cpp", "    u64 total_usage = 0;\n    for (const size_t heap : valid_heaps) {\n        total_usage += memory_budget_props.heapUsage[heap];\n    }\n    return total_usage;", "    u64 total_usage = 0;\n    u64 total_budget = 0;\n    for (const size_t heap : valid_heaps) {\n        total_usage += memory_budget_props.heapUsage[heap];\n        if (current_budget) total_budget += memory_budget_props.heapBudget[heap];\n    }\n    if (current_budget) *current_budget = total_budget;\n    return total_usage;")
    replace(root / "gpu/shadps4/video_core/texture_cache/texture_cache.cpp", "        total_used_memory = instance.GetDeviceMemoryUsage();", "        // Usage and budget must describe the same driver snapshot.\n        u64 current_budget = 0;\n        total_used_memory = instance.GetDeviceMemoryUsage(&current_budget);")
    replace(root / "gpu/shadps4/video_core/texture_cache/texture_cache.cpp", "            u64 budget = forced_budget ? forced_budget : instance.GetDeviceMemoryBudgetNow();", "            u64 budget = forced_budget ? forced_budget : current_budget;")
    replace(root / "gpu/shadps4/video_core/texture_cache/texture_cache.cpp", "    size_t alf_skipped=0;\n    const size_t alf_scan_limit=256;", "    size_t alf_skipped=0;\n    const size_t alf_scan_limit=256;\n    static const bool alf_gc_wait_filter = [] {\n        const char* opt = std::getenv(\"GOW3_ALF_GC_WAIT_FILTER\");\n        return std::getenv(\"BB_AOT\") && opt && std::strcmp(opt, \"1\") == 0;\n    }();")
    replace(root / "gpu/shadps4/video_core/texture_cache/texture_cache.cpp", "        if (!alf_gc) --num_deletions;\n        ResolveReadbacks(image.info.guest_address, image.info.guest_size, true,\n                         ReadbackSource::CacheCleanup);", "        if (!alf_gc) --num_deletions;\n        // An ineligible candidate is not evicted. Avoid resolving its pending\n        // readbacks merely to reject it below. Guest consumers still resolve\n        // their own readbacks. Recheck eligibility after any actual wait.\n        // Never use this shortcut in critical pressure.\n        if (alf_gc_wait_filter && total_used_memory < critical_gc_memory &&\n            image.SafeToDownload() && (image.info.IsTiled() || !pressured)) {\n            ++gc_skipped_waits;\n            return false;\n        }\n        ResolveReadbacks(image.info.guest_address, image.info.guest_size, true,\n                         ReadbackSource::CacheCleanup);")
    replace(root / "gpu/shadps4/video_core/texture_cache/texture_cache.h", "    u64 gc_evictions = 0, gc_downloads = 0; ///< gow3: pressure report", "    u64 gc_evictions = 0, gc_downloads = 0; ///< gow3: pressure report\n    u64 gc_skipped_waits = 0; ///< Alf: rejected GC candidates before readback")
    replace(root / "gpu/shadps4/video_core/texture_cache/texture_cache.cpp", "            gc_report_time = now;\n            gc_evictions = gc_downloads = 0;", "            if (alf_gc_wait_filter) {\n                std::printf(\"ALF_V56_GC skipped_candidate_waits=%llu\\n\",\n                            static_cast<unsigned long long>(gc_skipped_waits));\n            }\n            gc_report_time = now;\n            gc_evictions = gc_downloads = gc_skipped_waits = 0;")
elif mode == "launcher":
    replace(root / "android-launcher/app/src/main/java/com/gow3/android/feature/home/HomeScreen.kt", "                    \"alf_gc_accounting\" to \"Texture GC: count actual evictions (experimental)\",", "                    \"alf_gc_accounting\" to \"Texture GC: count actual evictions (experimental)\",\n                    \"alf_gc_wait_filter\" to \"Texture GC: skip ineligible readback waits (experimental)\",")
    replace(root / "android-launcher/app/src/main/java/ro/cobrabm/fexdroid/GameActivity.java", "                if (\"1\".equals(setting(\"alf_gc_accounting\"))) env.put(\"GOW3_ALF_GC_ACCOUNTING\",\"1\");", "                if (\"1\".equals(setting(\"alf_gc_accounting\"))) env.put(\"GOW3_ALF_GC_ACCOUNTING\",\"1\");\n                if (\"1\".equals(setting(\"alf_gc_wait_filter\"))) env.put(\"GOW3_ALF_GC_WAIT_FILTER\",\"1\");")
    replace(root / "android-launcher/app/src/main/java/com/gow3/android/feature/home/HomeScreen.kt", "                HomeAction(\"V5.5 Queue A/B • restore 8 submissions\", iconRes = R.drawable.ic_tune,", "                HomeAction(\"V5.6 Queue A/B • restore 8 submissions\", iconRes = R.drawable.ic_tune,")
    replace(root / "android-launcher/app/src/main/java/com/gow3/android/feature/home/HomeScreen.kt", "V5.5 Queue A/B • limit to 4 submissions", "V5.6 Queue A/B • limit to 4 submissions")
    replace(root / "android-launcher/app/src/main/java/com/gow3/android/feature/home/HomeScreen.kt", "V5.5 Strict CPU/GPU • Auto affinity • async OFF", "V5.6 Strict CPU/GPU • Auto affinity • async OFF")
    replace(root / "android-launcher/app/src/main/java/com/gow3/android/feature/home/HomeScreen.kt", "V5.5 Performance Recovery • Auto + cache", "V5.6 Performance Recovery • Auto + cache")
    replace(root / "android-launcher/app/src/main/java/com/gow3/android/feature/home/HomeScreen.kt", "ALF V5.5 • CPU/GPU STABILITY", "ALF V5.6 • MEMORY / CPU-GPU STABILITY")
    replace(root / "android-launcher/app/src/main/java/com/gow3/android/feature/home/HomeScreen.kt", "V5.5 stability preset • 424p / 60 FPS • async OFF", "V5.6 stability preset • 424p / 60 FPS • async OFF")
else:
    raise ValueError(mode)
