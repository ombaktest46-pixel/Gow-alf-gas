"""Add real launcher controls and an opt-in native scene mip bias."""
from pathlib import Path
import sys

def replace(path, before, after):
    text = path.read_text()
    if text.count(before) != 1:
        raise ValueError(f"Missing/ambiguous anchor: {path}: {before}")
    path.write_text(text.replace(before, after))

mode, root = sys.argv[1], Path(sys.argv[2])
if mode == "launcher":
    src = root / "android-launcher/app/src/main/java"
    home = src / "com/gow3/android/feature/home/HomeScreen.kt"
    game = src / "ro/cobrabm/fexdroid/GameActivity.java"
    from shutil import copy2
    copy2(Path(__file__).resolve().parent / "AlfAssetInventory.java", game.parent)
    replace(home,
        '        HomeSection(stringResource(R.string.home_section_video)) {',
        '''        if (supportsAot && !ro.cobrabm.fexdroid.GpuDriverManager.useMaliRuntime(context)) {
            HomeSection("ALF PERFORMANCE • ORIGINAL RENDERER") {
                val effects = listOf("patch_disable_ssao", "patch_disable_motion_blur",
                    "patch_disable_dof", "patch_disable_bloom", "disable_dynamic_shadows")
                fun update(values: Map<String, String>) {
                    if (!applyChanges(values)) Toast.makeText(context,
                        "Could not save graphics settings", Toast.LENGTH_SHORT).show()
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
                Text("This build keeps the original native renderer. Guest patches require validated signatures; recompile ARM64 when requested. Experimental native texture, affinity and eviction changes are not present. Diagnostics logs CPU/GPU waits.",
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
