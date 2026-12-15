"""Expose existing upstream compatibility switches; leave the native runtime intact."""
from pathlib import Path
import sys

root = Path(sys.argv[1]) / "android-launcher/app/src/main/java"
home = root / "com/gow3/android/feature/home/HomeScreen.kt"
game = root / "ro/cobrabm/fexdroid/GameActivity.java"

def replace(path, before, after):
    text = path.read_text()
    if text.count(before) != 1:
        raise ValueError(f"Missing or ambiguous anchor: {path}: {before}")
    path.write_text(text.replace(before, after))

replace(home,
    '        HomeSection(stringResource(R.string.home_section_video)) {',
    '''        if (supportsAot && !ro.cobrabm.fexdroid.GpuDriverManager.useMaliRuntime(context)) {
            HomeSection("ALF STABILITY • V4.7") {
                Text("Original AOT and scheduler; opt-in V4 native optimizations. Test one option at a time; changes apply at the next game launch.", color = LauncherColors.textMuted, fontSize = 12.sp)
                fun update(values: Map<String, String>) {
                    if (!applyChanges(values)) Toast.makeText(context,
                        "Could not save stability settings", Toast.LENGTH_SHORT).show()
                }
                val switches = listOf(
                    Triple("alf_disable_binding_memo", "Disable command-state cache", "0"),
                    Triple("alf_disable_record_thread", "Disable threaded recording (also disables cache)", "0"),
                    Triple("alf_disable_early_kicks", "Disable early command handoffs", "0")
                )
                for ((key, label, default) in switches) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text(label, Modifier.weight(1f), color = LauncherColors.textPrimary)
                        Switch(checked = (iniValues[key] ?: default) == "1",
                            enabled = !aotBusy && !pkgInstallBusy,
                            onCheckedChange = { on ->
                                val value = if (on) "1" else "0"
                                val updates = if (key == "alf_disable_file_mods")
                                    mapOf(key to value, "load_mods" to if (on) "0" else "1")
                                else mapOf(key to value)
                                update(updates)
                            })
                    }
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Enable WAD Mods", Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = iniValues["load_mods"] != "0", enabled = !aotBusy && !pkgInstallBusy,
                        onCheckedChange = { on -> update(mapOf("load_mods" to if (on) "1" else "0",
                            "alf_disable_file_mods" to if (on) "0" else "1")) })
                }
                Text("Mounted WAD count is reported in the in-game Performance HUD.", color = LauncherColors.textMuted, fontSize = 12.sp)
                HomeAction("Set 30 FPS target", iconRes = R.drawable.ic_frames,
                    enabled = !aotBusy && !pkgInstallBusy) {
                    update(FpsSelection.settings("30"))
                }
                HomeAction("Reset compatibility switches", iconRes = R.drawable.ic_tune,
                    enabled = !aotBusy && !pkgInstallBusy) {
                    update(mapOf("alf_disable_binding_memo" to "0",
                        "alf_disable_record_thread" to "0", "alf_disable_early_kicks" to "0",
                        "alf_disable_file_mods" to "0", "load_mods" to "1"))
                }
                Text("Use Auto CPU affinity and the same compatible Turnip for comparison. WAD originals and saves are never removed. Do not use System Vulkan 1.1.", color = LauncherColors.textMuted, fontSize = 12.sp)
            }
        }
        HomeSection(stringResource(R.string.home_section_video)) {''')
replace(game,
    '            GpuDriverManager.configureEnvironment(this,env);',
    '''            GpuDriverManager.configureEnvironment(this,env);
            if ("com.gow3.android.bionic.ub2".equals(getPackageName()) &&
                !GpuDriverManager.useMaliRuntime(this)) {
                boolean serial = "1".equals(setting("alf_disable_record_thread"));
                boolean noMemo = serial || "1".equals(setting("alf_disable_binding_memo"));
                boolean noKicks = "1".equals(setting("alf_disable_early_kicks"));
                if (noMemo) env.put("GOW3_UB2_BIND_MEMO","0");
                if (serial) env.put("GOW3_VK_RECORD_THREAD","0");
                if (noKicks) {
                    env.put("GOW3_UB2_EARLY_COPY_KICK","0");
                    env.put("GOW3_UB2_COMPACT_KICK","0");
                }
                android.util.Log.i("GoW3", "ALF_STABILITY v4=1 no_memo="+noMemo+
                    " serial="+serial+" no_early_kicks="+noKicks);
            }''')
print("Stability launcher overlay applied")
