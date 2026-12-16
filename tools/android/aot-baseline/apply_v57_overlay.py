"""Alf V5.7: synchronous atomic shader profile and cached GPU timeline diagnostics."""
from pathlib import Path
import subprocess
import sys

mode, root = sys.argv[1], Path(sys.argv[2])
subprocess.run([sys.executable, str(Path(__file__).with_name("apply_v56_overlay.py")), mode, str(root)], check=True)

def replace(path, before, after, expected=1):
    text = path.read_text()
    if text.count(before) != expected:
        raise ValueError(f"Missing/ambiguous V5.7 anchor: {path}: {before[:120]}")
    path.write_text(text.replace(before, after))

if mode == "native":
    replace(root / "gpu/shadps4/video_core/cache_storage.cpp", "template <typename T>\nbool WriteVector(const BlobType type, std::filesystem::path&& path_, std::vector<T>&& v) {", "// The small compatibility profile must be committed before startup continues.\ntemplate <typename T>\nbool WritePlainProfile(std::filesystem::path path, const std::vector<T>& data) {\n    using namespace Common::FS;\n    path.replace_extension(GetBlobFileExtension(BlobType::ShaderProfile));\n    auto temp = path;\n    temp += \".tmp\";\n    bool complete = false;\n    {\n        const auto file = IOFile{temp, FileAccessMode::Create};\n        complete = file.IsOpen() && file.Write(data) == data.size();\n    }\n    std::error_code error;\n    if (complete) {\n        std::filesystem::rename(temp, path, error);\n        if (!error) return true;\n    }\n    std::filesystem::remove(temp, error);\n    return false;\n}\n\ntemplate <typename T>\nbool WriteVector(const BlobType type, std::filesystem::path&& path_, std::vector<T>&& v) {\n    if (type == BlobType::ShaderProfile && !EmulatorSettings.IsPipelineCacheArchived()) {\n        // All writes to the profile use this synchronous path. Other shader\n        // blobs retain the existing FIFO worker and atomic file replacement.\n        const bool saved = WritePlainProfile(path_, v);\n        if (saved) {\n            LOG_INFO(Render, \"ALF_V57_PROFILE committed {} bytes to {}\", v.size() * sizeof(T),\n                     path_.string());\n        } else {\n            LOG_ERROR(Render, \"ALF_V57_PROFILE write failed: {}\", path_.string());\n        }\n        return saved;\n    }", 1)
    replace(root / "gpu/shadps4/video_core/cache_storage.cpp", "        const auto file = IOFile{path, FileAccessMode::Read};\n        v.resize(file.GetSize() / sizeof(T));\n        file.Read(v);", "        const auto file = IOFile{path, FileAccessMode::Read};\n        if (!file.IsOpen()) {\n            v.clear();\n            return;\n        }\n        const auto bytes = file.GetSize();\n        if (bytes % sizeof(T) != 0) {\n            v.clear();\n            LOG_WARNING(Render, \"Ignoring misaligned cache blob {}\", path.string());\n            return;\n        }\n        v.resize(bytes / sizeof(T));\n        if (file.Read(v) != v.size()) {\n            v.clear();\n            LOG_WARNING(Render, \"Ignoring incomplete cache blob {}\", path.string());\n        }", 1)
    replace(root / "gpu/shadps4/video_core/renderer_vulkan/vk_pipeline_serialization.cpp", "        Storage::DataBase::Instance().Save(Storage::BlobType::ShaderProfile, \"profile\",\n                                           std::move(profile_data));", "        if (!Storage::DataBase::Instance().Save(Storage::BlobType::ShaderProfile, \"profile\",\n                                                std::move(profile_data))) {\n            LOG_ERROR(Render, \"ALF_V57_PROFILE not persisted; next startup may require recompilation\");\n        }", 2)
    replace(root / "gpu/shadps4/video_core/renderer_vulkan/vk_scheduler.cpp", "        std::fflush(stderr);\n    }\n    ASSERT_MSG(submit_result != vk::Result::eErrorDeviceLost, \"Device lost during submit\");", "        // KnownGpuTick is a cached atomic value, not a Vulkan query.\n        const auto known_tick = work_semaphore.KnownGpuTick();\n        std::fprintf(stderr, \"ALF_V57_TIMELINE known_completed=%llu pending_estimate=%llu\\n\",\n                     static_cast<unsigned long long>(known_tick),\n                     static_cast<unsigned long long>(signal_value > known_tick ?\n                         signal_value - known_tick : 0));\n        std::fflush(stderr);\n    }\n    ASSERT_MSG(submit_result != vk::Result::eErrorDeviceLost, \"Device lost during submit\");", 1)
elif mode == "launcher":
    replace(root / "android-launcher/app/src/main/java/com/gow3/android/feature/home/HomeScreen.kt", "ALF V5.6 • MEMORY / CPU-GPU STABILITY", "ALF V5.7 • SHADER CACHE / VULKAN STABILITY")
    replace(root / "android-launcher/app/src/main/java/com/gow3/android/feature/home/HomeScreen.kt", "V5.6 Queue A/B • restore 8 submissions", "V5.7 Queue A/B • restore 8 submissions")
    replace(root / "android-launcher/app/src/main/java/com/gow3/android/feature/home/HomeScreen.kt", "V5.6 Queue A/B • limit to 4 submissions", "V5.7 Queue A/B • limit to 4 submissions")
    replace(root / "android-launcher/app/src/main/java/com/gow3/android/feature/home/HomeScreen.kt", "V5.6 Strict CPU/GPU • Auto affinity • async OFF", "V5.7 Strict CPU/GPU • Auto affinity • async OFF")
    replace(root / "android-launcher/app/src/main/java/com/gow3/android/feature/home/HomeScreen.kt", "V5.6 Performance Recovery • Auto + cache", "V5.7 Performance Recovery • Auto + cache")
    replace(root / "android-launcher/app/src/main/java/com/gow3/android/feature/home/HomeScreen.kt", "V5.6 stability preset • 424p / 60 FPS • async OFF", "V5.7 stability preset • 424p / 60 FPS • async OFF")
else:
    raise ValueError(mode)
