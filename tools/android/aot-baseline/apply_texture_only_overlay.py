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
            HomeSection("ALF PERFORMANCE • TEXTURE ONLY") {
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
                    Text("Original renderer texture LOD", Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = iniValues["ub2_texture_lod"] == "1", enabled = !aotBusy && !pkgInstallBusy,
                        onCheckedChange = { update(mapOf("ub2_texture_lod" to if (it) "1" else "0")) })
                }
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
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Async shaders", Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = iniValues["async_shaders"] != "0",
                        enabled = !aotBusy && !pkgInstallBusy,
                        onCheckedChange = { on -> update(mapOf("async_shaders" to if (on) "1" else "0")) })
                }
                Text("A/B stability test: turn asynchronous shader work off without changing other settings. Restart game to apply.", color = LauncherColors.textMuted, fontSize = 12.sp)
                HomeAction("Restore combat scheduling (async / queue 2)", iconRes = R.drawable.ic_tune,
                    enabled = !aotBusy && !pkgInstallBusy) {
                    update(mapOf("async_shaders" to "1", "frames_queued" to "2",
                        "alf_one_shader_worker" to "0"))
                }
                HomeAction("Low effects preset • 424p / 30 FPS", iconRes = R.drawable.ic_tune,
                    enabled = !aotBusy && !pkgInstallBusy) {
                    update(effects.associateWith { "1" } + mapOf(
                        "patch_disable_soft_particles" to "1", "patch_msaa_1x" to "1",
                        "render_resolution" to "424p", "fps_limit" to "30", "engine_fps" to "60",
                        "perf_diagnostics" to "1"))
                }
                HomeAction("Extreme combat preset • 424p / 60 FPS", iconRes = R.drawable.ic_tune,
                    enabled = !aotBusy && !pkgInstallBusy) {
                    update(effects.associateWith { "1" } + mapOf(
                        "alf_very_low_texture" to "2", "patch_disable_soft_particles" to "1",
                        "patch_msaa_1x" to "1", "render_resolution" to "424p",
                        "fps_limit" to "60", "engine_fps" to "60",
                        "perf_diagnostics" to "1"))
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("MSAA 1x (guest patch)", Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = iniValues["patch_msaa_1x"] == "1", enabled = !aotBusy && !pkgInstallBusy,
                        onCheckedChange = { update(mapOf("patch_msaa_1x" to if (it) "1" else "0")) })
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
                Text("Texture-only native overlay: mip 2/4 on eligible scene samplers, with nearest filtering in Extreme. Original cache capacities, scheduling, affinity policy and eviction remain unchanged. Guest patches require validated signatures; recompile ARM64 when requested. No asset deletion.",
                    color = LauncherColors.textMuted, fontSize = 12.sp)
            }
        }
        HomeSection(stringResource(R.string.home_section_video)) {''')
    replace(game,
        '            GpuDriverManager.configureEnvironment(this,env);',
        '''            GpuDriverManager.configureEnvironment(this,env);
            if ("com.gow3.android.bionic.ub2".equals(getPackageName()) &&
                !GpuDriverManager.useMaliRuntime(this)) {
                if ("1".equals(setting("alf_one_shader_worker"))) env.put("GOW3_GPU_COMPILER_WORKERS","1");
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
