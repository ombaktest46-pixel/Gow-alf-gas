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
    renderer = root / "gpu/shadps4/video_core/renderer_vulkan/vk_rasterizer.cpp"
    # Keep the upstream world-pass predicate, but allow the separate Alf option
    # on dense A6xx even when UB2 binding memo is disabled. No changes to guest
    # geometry, depth samplers, memory allocations or UI render targets.
    replace(renderer,
        "    const bool world=mip_opt && scheduler.Ub2BindingMemoEnabled() &&",
        """    static const bool alf_very_low=[] {
        const char* opt=std::getenv("GOW3_ALF_VERY_LOW_TEXTURE");
        return opt && opt[0]=='1' && opt[1]=='\\0';
    }();
    const bool world=(alf_very_low || (mip_opt && scheduler.Ub2BindingMemoEnabled())) &&""")
    replace(renderer,
        "ssharp.xy_min_filter!=AmdGpu::Filter::Point ? 0.5f : 0.0f;",
        """ssharp.xy_min_filter!=AmdGpu::Filter::Point ? (alf_very_low ? 2.0f : 0.5f) : 0.0f;
        if (alf_very_low && texture_bias > 0.0f) {
            static const bool reported=[] {
                std::printf("ALF: Very Low Texture scene LOD +2 active\\n");
                return true;
            }();
            (void)reported;
        }""")
elif mode == "launcher":
    src = root / "android-launcher/app/src/main/java"
    home = src / "com/gow3/android/feature/home/HomeScreen.kt"
    game = src / "ro/cobrabm/fexdroid/GameActivity.java"
    replace(home,
        '        HomeSection(stringResource(R.string.home_section_video)) {',
        '''        if (supportsAot && !ro.cobrabm.fexdroid.GpuDriverManager.useMaliRuntime(context)) {
            HomeSection("ALF VERY LOW GRAPHICS") {
                val effects = listOf("patch_disable_ssao", "patch_disable_motion_blur",
                    "patch_disable_dof", "patch_disable_bloom", "disable_dynamic_shadows")
                fun update(values: Map<String, String>) {
                    if (!applyChanges(values)) Toast.makeText(context,
                        "Could not save graphics settings", Toast.LENGTH_SHORT).show()
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Very Low Texture (+2 scene LOD)", Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = iniValues["alf_very_low_texture"] == "1", enabled = !aotBusy && !pkgInstallBusy,
                        onCheckedChange = { update(mapOf("alf_very_low_texture" to if (it) "1" else "0")) })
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
                Text("Texture uses existing scene mipmaps; not smaller allocations. Effect patches require matching executable signatures and may require ARM64 recompilation.",
                    color = LauncherColors.textMuted, fontSize = 12.sp)
            }
        }
        HomeSection(stringResource(R.string.home_section_video)) {''')
    replace(game,
        '            GpuDriverManager.configureEnvironment(this,env);',
        '''            GpuDriverManager.configureEnvironment(this,env);
            if ("com.gow3.android.bionic.ub2".equals(getPackageName()) &&
                !GpuDriverManager.useMaliRuntime(this) && "1".equals(setting("alf_very_low_texture"))) {
                env.put("GOW3_ALF_VERY_LOW_TEXTURE","1");
            }''')
else:
    raise ValueError(mode)
