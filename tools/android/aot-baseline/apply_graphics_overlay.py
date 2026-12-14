"""Add real launcher controls and an opt-in native scene mip bias."""
from pathlib import Path
import sys

def replace(path, before, after):
    text = path.read_text()
    if text.count(before) != 1:
        raise ValueError(f"Missing/ambiguous anchor: {path}: {before}")
    path.write_text(text.replace(before, after))

mode, root = sys.argv[1], Path(sys.argv[2])
if mode == "native":
    core = root / "gpu/shadps4/video_core"
    # Exact-key cache: more slots reduce collision churn in dense combat scenes.
    # A miss still follows the original map update, and retirement forgets the entry.
    dense = core / "buffer_cache/ub2_dense_cpu_policy.h"
    replace(dense, "std::array<Stamp, 4> stamps{};", "std::array<Stamp, 32> stamps{};")
    replace(dense, "return stamps[(reinterpret_cast<std::uintptr_t>(arena) >> 4) & 3];",
        """const auto key = reinterpret_cast<std::uintptr_t>(arena) >> 4;
        return stamps[(key ^ (key >> 5) ^ (key >> 10)) & 31];""")
    # Optional A870-style single-prime command processor placement. Do not
    # infer CPU numbering: require read-only hardware frequency and a unique top tier.
    policy = root / "gpu/shim/gow3_ub2_cpu_policy.h"
    replace(policy, "struct Policy {", """inline bool SelectSinglePrime(const cpu_set_t& allowed, const Scores& scores, cpu_set_t& prime) {
    CPU_ZERO(&prime);
    if (CPU_COUNT(&allowed) < 4) return false;
    unsigned long long best=0, runner_up=0;
    int chosen=-1;
    for (int c=0;c<CPU_SETSIZE;++c) {
        if (!CPU_ISSET(c,&allowed)) continue;
        if (!scores[c]) return false;
        if (scores[c]>best) { runner_up=best; best=scores[c]; chosen=c; }
        else if (scores[c]>runner_up) runner_up=scores[c];
    }
    if (chosen<0 || !runner_up || best<=runner_up || best-runner_up<runner_up/10) return false;
    CPU_SET(chosen,&prime);
    return true;
}

struct Policy {""")
    replace(policy, "        Scores scores{};\n        for (const char* field", """        Scores scores{};
        const char* alf=std::getenv("GOW3_ALF_COMBAT_CPU");
        if (alf && std::strcmp(alf,"1")==0 &&
            ReadScores(result.allowed,"cpufreq/cpuinfo_max_freq",scores) &&
            SelectSinglePrime(result.allowed,scores,result.prime)) {
            result.enabled=true;
            result.source="alf-single-prime-frequency";
            return result;
        }
        for (const char* field""")
    replace(policy, '? "prime-pair" : "fallback"', '? (CPU_COUNT(&p.prime)==1 ? "single-prime" : "prime-pair") : "fallback"')
    # Release an optional single-prime pin when Android cuts its frequency cap.
    # Never change cpusets/governors; restore only the original permitted mask.
    replace(policy, "inline void SampleThread(const char* role, unsigned* recorder_spin_us = nullptr) {",
        """inline bool AlfPrimeCapped(unsigned long long limit, unsigned long long hardware) {
    return limit && hardware && limit < hardware - hardware / 4;
}
inline void SampleThread(const char* role, unsigned* recorder_spin_us = nullptr) {""")
    replace(policy, "        if (recorder_spin_us && limit && hardware) {",
        """        const auto& placement=Get();
        if (std::strcmp(role,"GpuComm")==0 && placement.enabled &&
            std::strcmp(placement.source,"alf-single-prime-frequency")==0 &&
            AlfPrimeCapped(limit,hardware)) {
            cpu_set_t current{};
            if (sched_getaffinity(0,sizeof(current),&current)==0 && SameMask(current,placement.prime)) {
                if (sched_setaffinity(0,sizeof(placement.allowed),&placement.allowed)==0) {
                    cpu_set_t effective{};
                    if (sched_getaffinity(0,sizeof(effective),&effective)==0)
                        Report(role,"alf-cap-release",effective,placement.source);
                }
            }
        }
        if (recorder_spin_us && limit && hardware) {""")
    # The same policy already restores named host workers' inherited masks.
    # Test its new selection rules alongside the existing two-prime tests.
    cpu_test = root / "tests/test_ub2_cpu_policy.cpp"
    replace(cpu_test, "    assert(!Get().enabled);", """    CPU_ZERO(&allowed);
    for (int c=4;c<8;++c) { CPU_SET(c,&allowed); scores[c]=2420000; }
    scores[7]=3200000;
    assert(SelectSinglePrime(allowed,scores,pair) && CPU_COUNT(&pair)==1 && CPU_ISSET(7,&pair));
    scores[6]=3200000; assert(!SelectSinglePrime(allowed,scores,pair));
    scores[6]=0; assert(!SelectSinglePrime(allowed,scores,pair));
    assert(AlfPrimeCapped(1401600,3187200));
    assert(!AlfPrimeCapped(3000000,3187200));
    assert(!AlfPrimeCapped(0,3187200));
    assert(!Get().enabled);""")
    # Expand exact-key memo capacity without changing validation/invalidation.
    replace(core / "renderer_vulkan/vk_rasterizer.h",
        "std::array<TargetMemo, 64> target_memo{};",
        "std::array<TargetMemo, 128> target_memo{};")
    replace(core / "texture_cache/texture_cache.h",
        "std::array<SamplerMemoEntry, 64> sampler_memo{};",
        "std::array<SamplerMemoEntry, 128> sampler_memo{};")
    scheduler = core / "renderer_vulkan/vk_scheduler.cpp"
    replace(scheduler, "    constexpr u64 MaxAndroidInFlightSubmissions = 8;",
        """    static const u64 MaxAndroidInFlightSubmissions = [] {
        const char* opt = std::getenv("GOW3_ALF_LIMIT_SUBMISSIONS");
        const u64 count = opt && opt[0]=='1' && opt[1]=='\\0' ? 4 : 8;
        if (std::getenv("GOW3_ANDROID_PORT"))
            std::printf("ALF submission limit: %llu (bounded path only)\\n", (unsigned long long)count);
        return count;
    }();""")
    replace(scheduler,
        '    ASSERT_MSG(submit_result != vk::Result::eErrorDeviceLost, "Device lost during submit");',
        """    if (submit_result == vk::Result::eErrorDeviceLost) {
        std::fprintf(stderr, "ALF_DEVICE_LOST submit_tick=%llu bounded=%d limit=%llu waits=%u signals=%u\\n",
            (unsigned long long)signal_value, int(bounded_submit),
            (unsigned long long)MaxAndroidInFlightSubmissions,
            unsigned(info.num_wait_semas), unsigned(info.num_signal_semas));
        std::fflush(stderr);
    }
    ASSERT_MSG(submit_result != vk::Result::eErrorDeviceLost, "Device lost during submit");""")
    renderer = core / "renderer_vulkan/vk_rasterizer.cpp"
    replace(renderer,
        """    const bool world=mip_opt && scheduler.Ub2BindingMemoEnabled() &&
        stage.sw_stage==Shader::SwStage::Fragment && db_desc.first &&
        Regs().depth_control.depth_enable && !Regs().IsClipDisabled() &&
        !upscaler->Enabled() && !FrameCapture::Active();""",
        """    static const int alf_texture_level=[] {
        const char* opt=std::getenv("GOW3_ALF_VERY_LOW_TEXTURE");
        const int level=opt && opt[0]=='2' && opt[1]=='\\0' ? 4 :
            (opt && opt[0]=='1' && opt[1]=='\\0' ? 2 : 0);
        std::printf("ALF texture mode: %s (minimum mip target %d)\\n", level==4 ? "Extreme Low" : level==2 ? "Very Low" : "Original", level);
        return level;
    }();
    const bool scene=stage.sw_stage==Shader::SwStage::Fragment && db_desc.first &&
        Regs().depth_control.depth_enable && !Regs().IsClipDisabled() &&
        !FrameCapture::Active();
    const bool world=mip_opt && scheduler.Ub2BindingMemoEnabled() && scene &&
        !upscaler->Enabled();
    // Allow the explicit Alf quality override for depth-tested color scene
    // draws even when the spatial upscaler is active. No compute or depth samplers.
    const bool alf_scene=alf_texture_level>0 && scene && cb_descs[0].first;""")
    replace(renderer,
        """        const float texture_bias=world && !sampler.is_depth &&
            ssharp.mip_filter!=AmdGpu::MipFilter::None &&
            ssharp.xy_min_filter!=AmdGpu::Filter::Point ? 0.5f : 0.0f;
        const auto vk_sampler = texture_cache.GetSampler(ssharp, Regs().ta_bc_base,
            sampler.is_depth ? true : false, sampler.is_depth ? 0.0f : sampler_lod_bias+texture_bias);""",
        """        const bool filtered=!sampler.is_depth &&
            ssharp.mip_filter!=AmdGpu::MipFilter::None &&
            ssharp.xy_min_filter!=AmdGpu::Filter::Point;
        const int coarse=alf_scene && filtered ? alf_texture_level : 0;
        const float texture_bias=coarse ? float(coarse) : (world && filtered ? 0.5f : 0.0f);
        const auto vk_sampler = texture_cache.GetSampler(ssharp, Regs().ta_bc_base,
            sampler.is_depth ? true : false, sampler.is_depth ? 0.0f : sampler_lod_bias+texture_bias,
            coarse);""")
    cache = core / "texture_cache"
    # Opt-in memory relief: use the existing eviction path and retain all
    # readback, alias, age and resource-lifetime safeguards. No content removal.
    gc = cache / "texture_cache.cpp"
    replace(gc, "    bool clean_only = false;",
        """    bool clean_only = false;
    bool alf_bc_only = false;
    static const bool alf_relief = [] {
        const char* value = std::getenv("GOW3_ALF_TEXTURE_RELIEF");
        return value && std::strcmp(value, "1") == 0;
    }();""")
    replace(gc, """        if (clean_only && True(image.flags & ImageFlagBits::GpuModified)) {
            return false;
        }
        --num_deletions;""",
        """        if (clean_only && True(image.flags & ImageFlagBits::GpuModified)) {
            return false;
        }
        if (alf_bc_only) {
            const auto fmt = image.info.pixel_format;
            const bool compressed = fmt >= vk::Format::eBc1RgbUnormBlock &&
                                    fmt <= vk::Format::eBc7SrgbBlock;
            if (!compressed || !image.usage.texture || image.usage.storage ||
                image.usage.render_target || image.usage.depth_target || image.usage.vo_surface ||
                image.binding.is_bound || image.binding.is_target || image.scene_proxy ||
                True(image.flags & ImageFlagBits::Aliased) || image.SafeToDownload()) {
                return false;
            }
        }
        --num_deletions;""")
    replace(gc, "    if (low_memory && total_used_memory >= pressure_gc_memory) {",
        """    // In the warning band, reclaim a small number of older, clean
    // compressed sampled textures before the regular pressure pass is needed.
    // They can be recreated from guest memory if reused. This does not change
    // the driver's dynamic budget or bypass any synchronization.
    if (alf_relief && low_memory && instance.CanReportMemoryUsage() &&
        pressure_gc_memory > trigger_gc_memory && total_used_memory < pressure_gc_memory &&
        gc_tick >= 24 && (gc_tick % 8 == 0)) {
        configure(false);
        clean_only = true;
        alf_bc_only = true;
        num_deletions = 8;
        const auto before = gc_evictions;
        lru_cache.ForEachItemBelow(gc_tick - 24, clean_up);
        const auto reclaimed = gc_evictions - before;
        if (reclaimed && gc_tick % 64 == 0) {
            std::printf("ALF_TEXTURE_RELIEF clean_bc_evicted=%llu usage_mib=%llu pressure_mib=%llu\\n",
                (unsigned long long)reclaimed, (unsigned long long)(total_used_memory >> 20),
                (unsigned long long)(pressure_gc_memory >> 20));
        }
        alf_bc_only = false;
        clean_only = false;
        if (total_used_memory < trigger_gc_memory) return;
    }
    if (low_memory && total_used_memory >= pressure_gc_memory) {""")
    replace(cache / "texture_cache.h",
        "bool is_depth, float extra_lod_bias = 0.0f);",
        "bool is_depth, float extra_lod_bias = 0.0f, int alf_coarse = 0);")
    replace(cache / "texture_cache.h", "        bool depth{};\n    };\n    std::array<SamplerMemoEntry",
        "        bool depth{};\n        int alf_coarse{};\n    };\n    std::array<SamplerMemoEntry")
    replace(cache / "texture_cache.cpp", "const bool is_depth, float extra_lod_bias) {",
        "const bool is_depth, float extra_lod_bias, int alf_coarse) {")
    replace(cache / "texture_cache.cpp",
        "u64(std::bit_cast<u32>(extra_lod_bias)));",
        "u64(std::bit_cast<u32>(extra_lod_bias)) | (u64(alf_coarse) << 32));")
    replace(cache / "texture_cache.cpp",
        "memo.depth == is_depth && memo.lod_bias_bits == bias_bits &&",
        "memo.depth == is_depth && memo.lod_bias_bits == bias_bits && memo.alf_coarse == alf_coarse &&")
    replace(cache / "texture_cache.cpp",
        "is_depth, extra_lod_bias);",
        "is_depth, extra_lod_bias, alf_coarse);")
    replace(cache / "texture_cache.cpp",
        "handle, bias_bits, is_depth};",
        "handle, bias_bits, is_depth, alf_coarse};")
    replace(cache / "sampler.h", "float extra_lod_bias = 0.0f);",
        "float extra_lod_bias = 0.0f, int alf_coarse = 0);")
    replace(cache / "sampler.cpp", "#include <algorithm>",
        "#include <algorithm>\n#include <atomic>\n#include <cstdio>")
    replace(cache / "sampler.cpp", "float extra_lod_bias) {",
        "float extra_lod_bias, int alf_coarse) {")
    replace(cache / "sampler.cpp",
        "instance.IsAnisotropicFilteringSupported() && (game_anisotropy || force_anisotropy);",
        "!alf_coarse && instance.IsAnisotropicFilteringSupported() && (game_anisotropy || force_anisotropy);")
    replace(cache / "sampler.cpp", "    const vk::SamplerCreateInfo sampler_ci = {",
        """    // A positive bias alone does not reliably affect explicit LOD sampling.
    // Clamp the minimum mip to two only where the guest permits that range.
    const float min_lod = alf_coarse
        ? std::max(sampler.MinLod(), std::min(float(alf_coarse), sampler.MaxLod()))
        : sampler.MinLod();
    if (alf_coarse) {
        static std::atomic<unsigned> total{0}, changed{0};
        const auto n=total.fetch_add(1, std::memory_order_relaxed)+1;
        if (min_lod > sampler.MinLod()) changed.fetch_add(1, std::memory_order_relaxed);
        if (n <= 8 || n % 128 == 0) {
            std::printf("ALF sampler v3: created=%u minMipRaised=%u guestMin=%.2f guestMax=%.2f effectiveMin=%.2f anisotropy=off\\n",
                n, changed.load(std::memory_order_relaxed), sampler.MinLod(), sampler.MaxLod(), min_lod);
        }
    }
    const vk::SamplerCreateInfo sampler_ci = {""")
    replace(cache / "sampler.cpp", ".minLod = sampler.MinLod(),", ".minLod = min_lod,")
    replace(cache / "sampler.cpp", ".minFilter = LiverpoolToVK::Filter(sampler.xy_min_filter),", ".minFilter = alf_coarse == 4 ? vk::Filter::eNearest : LiverpoolToVK::Filter(sampler.xy_min_filter),")
    replace(cache / "sampler.cpp", ".mipmapMode = LiverpoolToVK::MipFilter(sampler.mip_filter),", ".mipmapMode = alf_coarse == 4 ? vk::SamplerMipmapMode::eNearest : LiverpoolToVK::MipFilter(sampler.mip_filter),")
elif mode == "launcher":
    src = root / "android-launcher/app/src/main/java"
    home = src / "com/gow3/android/feature/home/HomeScreen.kt"
    game = src / "ro/cobrabm/fexdroid/GameActivity.java"
    from shutil import copy2
    copy2(Path(__file__).resolve().parent / "AlfAssetInventory.java", game.parent)
    replace(home,
        '        HomeSection(stringResource(R.string.home_section_video)) {',
        '''        if (supportsAot && !ro.cobrabm.fexdroid.GpuDriverManager.useMaliRuntime(context)) {
            HomeSection("ALF PERFORMANCE • EXPERIMENTAL RENDERER") {
                val effects = listOf("patch_disable_ssao", "patch_disable_motion_blur",
                    "patch_disable_dof", "patch_disable_bloom", "disable_dynamic_shadows")
                fun update(values: Map<String, String>) {
                    if (!applyChanges(values)) Toast.makeText(context,
                        "Could not save graphics settings", Toast.LENGTH_SHORT).show()
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Very Low Texture (minimum mip 2)", Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = iniValues["alf_very_low_texture"] == "1", enabled = !aotBusy && !pkgInstallBusy,
                        onCheckedChange = { update(mapOf("alf_very_low_texture" to if (it) "1" else "0")) })
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Extreme Low Texture (minimum mip 4)", Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = iniValues["alf_very_low_texture"] == "2", enabled = !aotBusy && !pkgInstallBusy,
                        onCheckedChange = { update(mapOf("alf_very_low_texture" to if (it) "2" else "0")) })
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Combat CPU boost (experimental)", Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = iniValues["alf_combat_cpu"] == "1", enabled = !aotBusy && !pkgInstallBusy,
                        onCheckedChange = { update(mapOf("alf_combat_cpu" to if (it) "1" else "0")) })
                }
                Text("CPU boost uses a verified prime core and releases its pin if the OS caps clock below 75% of hardware maximum. Other workers keep their allowed mask.", color = LauncherColors.textMuted, fontSize = 12.sp)
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Combat diagnostics (CPU/GPU waits)", Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = iniValues["perf_diagnostics"] == "1", enabled = !aotBusy && !pkgInstallBusy,
                        onCheckedChange = { update(mapOf("perf_diagnostics" to if (it) "1" else "0")) })
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Shader workers: 1 (lower CPU contention)", Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = iniValues["alf_one_shader_worker"] == "1", enabled = !aotBusy && !pkgInstallBusy,
                        onCheckedChange = { update(mapOf("alf_one_shader_worker" to if (it) "1" else "0")) })
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Fast readback (previous completed frame)", Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = iniValues["stale_readback"] != "0" && iniValues["deferred_readback"] != "0",
                        enabled = !aotBusy && !pkgInstallBusy,
                        onCheckedChange = { on -> update(mapOf("deferred_readback" to "1",
                            "stale_readback" to if (on) "1" else "0")) })
                }
                Text("Experimental A/B: CPU may see previous GPU readback data. Restart game to apply. Disable if lighting, effects or gameplay become incorrect.", color = LauncherColors.textMuted, fontSize = 12.sp)
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Texture memory relief (experimental)", Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = iniValues["alf_texture_relief"] == "1",
                        enabled = !aotBusy && !pkgInstallBusy,
                        onCheckedChange = { on -> update(mapOf("alf_texture_relief" to if (on) "1" else "0")) })
                }
                Text("Earlier bounded eviction of older clean compressed sampled textures under low-memory pressure. Does not remove visible assets. May increase reloads; compare OFF/ON after restart.", color = LauncherColors.textMuted, fontSize = 12.sp)
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("GPU submission limit: 4 (Gaia A/B)", Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = iniValues["alf_limit_submissions"] == "1",
                        enabled = !aotBusy && !pkgInstallBusy,
                        onCheckedChange = { on -> update(mapOf("alf_limit_submissions" to if (on) "1" else "0")) })
                }
                Text("Reduces outstanding Vulkan submissions from 8 to 4. May reduce transient pressure or increase waits; no fence bypass.", color = LauncherColors.textMuted, fontSize = 12.sp)
                var scanBusy by remember { mutableStateOf(false) }
                HomeAction("Scan game assets for modding", iconRes = R.drawable.ic_tune,
                    enabled = !scanBusy && !aotBusy && !pkgInstallBusy && gameDir != null) {
                    val dir = gameDir
                    if (dir != null) {
                        scanBusy = true
                        ro.cobrabm.fexdroid.AlfAssetInventory.scan(context.applicationContext, dir) { message ->
                            scanBusy = false
                            Toast.makeText(context, message, Toast.LENGTH_LONG).show()
                        }
                    }
                }
                Text("Read-only relative file names and sizes go into exported logs. No game file is changed or copied.", color = LauncherColors.textMuted, fontSize = 12.sp)
                HomeAction("Restore combat scheduling (async / queue 2)", iconRes = R.drawable.ic_tune,
                    enabled = !aotBusy && !pkgInstallBusy) {
                    update(mapOf("async_shaders" to "1", "frames_queued" to "2",
                        "alf_one_shader_worker" to "0"))
                }
                HomeAction("Stability test • 424p / 30 FPS", iconRes = R.drawable.ic_tune,
                    enabled = !aotBusy && !pkgInstallBusy) {
                    update(mapOf("fps_limit" to "30", "engine_fps" to "60",
                        "render_resolution" to "424p", "alf_combat_cpu" to "0",
                        "alf_one_shader_worker" to "1", "frames_queued" to "1",
                        "async_shaders" to "0", "stale_readback" to "0",
                        "perf_diagnostics" to "1", "alf_very_low_texture" to "0"))
                }
                Text("Stability test keeps existing effect patches and driver; disables Alf texture override and async shader work for isolation. Re-enable options individually after testing. Turn frame generation off manually.", color = LauncherColors.textMuted, fontSize = 12.sp)
                HomeAction("Combat preset • 424p / 60 FPS", iconRes = R.drawable.ic_tune,
                    enabled = !aotBusy && !pkgInstallBusy) {
                    update(effects.associateWith { "1" } + mapOf(
                        "alf_very_low_texture" to "2", "patch_disable_soft_particles" to "1",
                        "patch_msaa_1x" to "1", "render_resolution" to "424p",
                        "fps_limit" to "60", "engine_fps" to "60",
                        "async_shaders" to "1", "frames_queued" to "2"))
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Very Low Effects", Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = effects.all { iniValues[it] == "1" }, enabled = !aotBusy && !pkgInstallBusy,
                        onCheckedChange = { on -> update(effects.associateWith { if (on) "1" else "0" }) })
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Very Low Particles (disable soft particles)", Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = iniValues["patch_disable_soft_particles"] == "1", enabled = !aotBusy && !pkgInstallBusy,
                        onCheckedChange = { update(mapOf("patch_disable_soft_particles" to if (it) "1" else "0")) })
                }
                Text("Extreme uses mip 4 when available, nearest min/mip filtering and no anisotropy on eligible scene samplers. Combat preset changes resolution and guest patches; compile ARM64 again. Actual resolution/effects require validated signatures. Diagnostics logs CPU/GPU waits. No change to CPU affinity or driver.",
                    color = LauncherColors.textMuted, fontSize = 12.sp)
            }
        }
        HomeSection(stringResource(R.string.home_section_video)) {''')
    replace(game,
        '            GpuDriverManager.configureEnvironment(this,env);',
        '''            GpuDriverManager.configureEnvironment(this,env);
            if ("com.gow3.android.bionic.ub2".equals(getPackageName()) &&
                !GpuDriverManager.useMaliRuntime(this)) {
                if ("1".equals(setting("alf_combat_cpu"))) env.put("GOW3_ALF_COMBAT_CPU","1");
                if ("1".equals(setting("alf_one_shader_worker"))) env.put("GOW3_GPU_COMPILER_WORKERS","1");
                if ("1".equals(setting("alf_texture_relief"))) env.put("GOW3_ALF_TEXTURE_RELIEF","1");
                if ("1".equals(setting("alf_limit_submissions"))) env.put("GOW3_ALF_LIMIT_SUBMISSIONS","1");
                String level=setting("alf_very_low_texture");
                if ("1".equals(level) || "2".equals(level)) env.put("GOW3_ALF_VERY_LOW_TEXTURE",level);
            }''')
    # Retain the complete failing session across manual restart. Do not suppress
    # device lost, attempt to reuse dead Vulkan handles, or automatically loop.
    replace(game,
        "                        game=null;\n                        // run-gow3.sh exits 4",
        """                        if (code==23) {
                            try {
                                java.nio.file.Files.copy(new File(BASE,"logs/android-game.log").toPath(),
                                    new File(BASE,"logs/last-gpu-assertion.log").toPath(),
                                    java.nio.file.StandardCopyOption.REPLACE_EXISTING);
                            } catch (java.io.IOException ignored) {}
                        }
                        game=null;
                        // run-gow3.sh exits 4""")
else:
    raise ValueError(mode)
