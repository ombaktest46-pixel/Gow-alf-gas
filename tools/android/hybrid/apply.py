"""Apply after the complete V5.7 overlay stack."""
from pathlib import Path
import shutil
import sys

mode, root = sys.argv[1], Path(sys.argv[2])
here = Path(__file__).resolve().parent

def edit(path, before, after):
    source = path.read_text()
    if source.count(before) != 1:
        raise ValueError(f"Unexpected anchor in {path}: {before}")
    path.write_text(source.replace(before, after))

if mode == "native":
    gpu = root / "gpu"
    scheduler = gpu / "shadps4/video_core/renderer_vulkan/vk_scheduler.cpp"
    shutil.copyfile(here / "wait_stats.h", scheduler.parent / "wait_stats.h")
    wait = "work_semaphore.Wait(signal_value - MaxAndroidInFlightSubmissions);"
    edit(scheduler, wait, "alf58::measure([&] { " + wait + " });")
    scheduler.write_text('#include "wait_stats.h"\n' + scheduler.read_text())
    with (gpu / "CMakeLists.txt").open("a") as cmake:
        cmake.write("""
if(ANDROID AND DEFINED ENV{ALF_WAIT_LIB})
    target_compile_definitions(gow3gpu PRIVATE ALF_RUST=1)
    target_link_libraries(gow3gpu PRIVATE "$ENV{ALF_WAIT_LIB}")
endif()
""")
elif mode == "launcher":
    java = root / "android-launcher/app/src/main/java"
    home = java / "com/gow3/android/feature/home/HomeScreen.kt"
    game = java / "ro/cobrabm/fexdroid/GameActivity.java"
    hud = game.with_name("PerfHudOverlay.java")
    edit(home, '    ScreenColumn {', '''    androidx.compose.runtime.LaunchedEffect(supportsAot, aotBusy, pkgInstallBusy) {
        if (supportsAot && !aotBusy && !pkgInstallBusy) {
            val defaults = mapOf("render_resolution" to "540p", "fps_limit" to "60",
                "async_shaders" to "0").filterKeys { iniValues[it].isNullOrBlank() }
            if (defaults.isNotEmpty() && !applyChanges(defaults)) {
                Toast.makeText(context, R.string.settings_save_failed, Toast.LENGTH_SHORT).show()
            }
        }
    }
    ScreenColumn {''')
    for path in (home, home.with_name("HomePopups.kt")):
        edit(path, '["render_resolution"] ?: "720p"', '["render_resolution"] ?: "540p"')
    edit(java / "com/gow3/android/data/LaunchParams.kt",
         'defaultValue = "720p"', 'defaultValue = "540p"')
    edit(game, 'displayResolution="720p"', 'displayResolution="540p"')
    edit(game.with_name("SettingsDialog.java"), 'get("render_resolution","720p")),5',
         'get("render_resolution","540p")),4')
    edit(home, 'Text("DAEDALUS · "', 'Text("ALF V5.8 · "')
    edit(home, 'val switches = listOf(\n                    Triple("alf_disable_binding_memo"',
         'val switches = androidx.compose.runtime.remember { listOf(\n'
         '                    Triple("alf_wait_trace", "Log Vulkan wait times", "0"),\n'
         '                    Triple("alf_disable_binding_memo"')
    edit(home, '                )\n                for ((key, label, default) in switches)',
         '                ) }\n                for ((key, label, default) in switches)')
    edit(home, 'update(mapOf("alf_disable_binding_memo" to "0",',
         'update(mapOf("alf_wait_trace" to "0", "alf_disable_binding_memo" to "0",')
    edit(game, 'boolean serial = "1".equals(setting("alf_disable_record_thread"));',
         '''if ("1".equals(setting("alf_wait_trace"))) env.put("GOW3_ALF_WAIT_TRACE","1");
                boolean serial = "1".equals(setting("alf_disable_record_thread"));''')
    edit(home, 'SHADER CACHE / VULKAN STABILITY', 'HYBRID NATIVE ENGINE')
    edit(home, 'Original AOT and scheduler; opt-in V4 native optimizations. Test one option at a time; changes apply at the next game launch.',
         'Changes apply on next launch. Enable wait logging only for diagnostics.')
    anchor = 'HomeAction("Set 30 FPS target"'
    edit(home, anchor, '''HomeAction("Balanced • 540p / 60 FPS", iconRes = R.drawable.ic_tune,
                    enabled = !aotBusy && !pkgInstallBusy) {
                    update(FpsSelection.settings("60") + mapOf("render_resolution" to "540p",
                        "async_shaders" to "0"))
                }
                ''' + anchor)
    home.write_text(home.read_text().replace("V5.7", "V5.8").replace(
        'iniValues["async_shaders"] != "0"', 'iniValues["async_shaders"] == "1"'))
    edit(hud, 'private String[] alfRows() {\n        return new String[]{alfRam,alfBattery,alfClock,alfCpuClock,alfFrame,alfMods,alfWad};',
         '''private final String[] alfDisplay = new String[7];
    private String[] alfRows() {
        alfDisplay[0]=alfRam; alfDisplay[1]=alfBattery; alfDisplay[2]=alfClock;
        alfDisplay[3]=alfCpuClock; alfDisplay[4]=alfFrame;
        alfDisplay[5]=alfMods; alfDisplay[6]=alfWad;
        return alfDisplay;''')
else:
    raise ValueError(mode)
