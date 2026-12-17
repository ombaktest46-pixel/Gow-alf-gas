"""ALF V7 launcher patch, after V6 and before assembly."""
from pathlib import Path
import sys

java=Path(sys.argv[1])/'android-launcher/app/src/main/java'
pkg=java/'ro/cobrabm/fexdroid'
home=java/'com/gow3/android/feature/home/HomeScreen.kt'
game=pkg/'GameActivity.java'
def edit(path, before, after):
    text=path.read_text()
    if text.count(before)!=1:
        raise ValueError((path,before))
    path.write_text(text.replace(before,after))

home.write_text(home.read_text().replace('V6.0','V8.1').replace('HYBRID NATIVE ENGINE','COMBAT & GRAPHICS'))
edit(home,'        if (supportsAot) {\n            HomeSection("ALF CPU CORE SELECTOR") {',
'''        if (supportsAot && !ro.cobrabm.fexdroid.GpuDriverManager.useMaliRuntime(context)) {
            HomeSection("V8.1   /   NATIVE ENGINE") {
                val ready = !aotBusy && !pkgInstallBusy
                val rate = if (iniValues["alf_pace45"] == "1") "45" else FpsSelection.selected(iniValues)
                val resolution = iniValues["render_resolution"] ?: "540p"
                val mods = if (iniValues["load_mods"] == "0" || iniValues["alf_disable_file_mods"] == "1") "Off" else "Enabled"
                Text("$resolution   •   $rate FPS   •   WAD Mods $mods", color = LauncherColors.textPrimary,
                    fontSize = 16.sp, fontWeight = FontWeight.SemiBold)
                fun saveProfile(values: Map<String,String>) {
                    if (!applyChanges(values)) Toast.makeText(context, R.string.settings_save_failed, Toast.LENGTH_SHORT).show()
                }
                HomeAction("Extreme Performance   •   424p / 60 FPS", R.drawable.ic_tune, ready) {
                    val prior = if (iniValues["alf_extreme_fx"] == "1") iniValues["alf_prev_soft"] else iniValues["patch_disable_soft_particles"]
                    saveProfile(FpsSelection.settings("60") + mapOf(
                        "render_resolution" to "424p", "async_shaders" to "0",
                        "alf_smart_readback" to "1", "deferred_readback" to "1", "stale_readback" to "0",
                        "alf_extreme_fx" to "1", "alf_prev_soft" to (prior ?: "0"),
                        "patch_disable_soft_particles" to "1", "alf_target_cache" to "1",
                        "alf_sampler_cache" to "1", "alf_dense_cache" to "1",
                        "alf_adaptive" to "1", "alf_prewarm" to "1"))
                }
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    for (choice in listOf("30","45","60")) {
                        PkgAction(if (choice == rate) "✓ $choice" else choice,
                            enabled = ready, modifier = Modifier.weight(1f),
                            action = { saveProfile(FpsSelection.settings(if (choice=="45") "60" else choice) +
                                ("alf_pace45" to if (choice=="45") "1" else "0")) })
                    }
                }
                Text("45 FPS limits renderer pacing with the guest at 60. Changes apply next launch.",
                    color = LauncherColors.textMuted, fontSize = 12.sp)
                for ((key,label) in remember { listOf(
                    "alf_adaptive" to "Adaptive GpuComm placement",
                    "alf81_trace" to "ALF81 GPU and memory diagnostics",
                    "alf_prewarm" to "Prioritize cached blended pipelines") }) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text(label,Modifier.weight(1f),color = LauncherColors.textPrimary)
                        Switch(checked = iniValues[key] == "1",enabled = ready,
                            onCheckedChange = { saveProfile(mapOf(key to if (it) "1" else "0")) })
                    }
                }
                Text("Prewarm affects background cache loading only. Driver binaries keep their on-demand path.",
                    color = LauncherColors.textMuted, fontSize = 12.sp)
            }
        }
        if (supportsAot) {
            HomeSection("ALF CPU CORE SELECTOR") {''')
# Clear the renderer cap on every normal FPS action, including V6 presets.
edit(home,'''        if (!Gow3Ini.write(gow3IniFile(context), values)) return false
        iniValues = iniValues + values''',
'''        val effective = if ("fps_limit" in values && "alf_pace45" !in values)
            values + ("alf_pace45" to "0") else values
        if (!Gow3Ini.write(gow3IniFile(context), effective)) return false
        iniValues = iniValues + effective''')
edit(home,'            val fps = FpsSelection.selected(iniValues)',
     '            val fps = if (iniValues["alf_pace45"] == "1") "45" else FpsSelection.selected(iniValues)')
edit(home,'        .padding(horizontal = 13.dp, vertical = 14.dp),','        .padding(horizontal = 14.dp, vertical = 16.dp),')
edit(pkg/'CombatFx.java','    static native void press();',
     '    static native void press();\n    static native int plan(boolean cap45, boolean adaptive, boolean prewarm);')
anchor='                boolean extreme = "1".equals(setting("alf_extreme_fx"));'
edit(game,anchor,'''                int plan70=CombatFx.plan("1".equals(setting("alf_pace45")),
                    "1".equals(setting("alf_adaptive")), "1".equals(setting("alf_prewarm")));
                String target70=(plan70 & 1)!=0 ? "45" : FpsSelection.selected(setting("fps_limit"),setting("engine_fps"));
                env.put("GOW3_ALF_FPS",target70);
                if ("1".equals(setting("alf81_trace"))) env.put("GOW3_ALF81_TRACE","1");
                if ((plan70 & 2)!=0) {
                    env.put("GOW3_ALF_ADAPTIVE","1");
                    env.put("GOW3_ALF_ROLE_SPLIT","1");
                }
                if ((plan70 & 4)!=0) env.put("GOW3_ALF_PREWARM","1");
                android.util.Log.i("GoW3","ALF70 plan="+plan70+" renderer_fps="+target70);
''' + anchor)
popup=home.with_name("HomePopups.kt")
edit(popup,'val fpsLimits = listOf("30", "60"', 'val fpsLimits = listOf("30", "45", "60"')
edit(popup,'mutableStateOf(FpsSelection.selected(ini))',
     'mutableStateOf(if (ini["alf_pace45"] == "1") "45" else FpsSelection.selected(ini))')
edit(popup,'HomePopupKind.FPS -> FpsSelection.settings(fps)',
     '''HomePopupKind.FPS -> if (fps == "45") FpsSelection.settings("60") + ("alf_pace45" to "1")
                        else FpsSelection.settings(fps)''')
edit(game,'                String marker = BASE+"/alf-attack.bin";',
     '''                env.put("GOW3_ALF_HINTS", BASE+"/combat-stages-v7.bin");
                String marker = BASE+"/alf-attack.bin";''')
edit(home,'Prewarm affects background cache loading only. Driver binaries keep their on-demand path.',
     'Profile attacks and exit normally to prioritize those shaders on the next background cache load. Driver binaries load on demand.')
