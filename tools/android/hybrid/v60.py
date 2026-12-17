"""V6 combat overlay, applied to the V5.9 build trees."""
from pathlib import Path
import shutil
import sys

mode, root = sys.argv[1], Path(sys.argv[2])
def edit(path, old, new, n=1):
    s = path.read_text()
    if s.count(old) != n:
        raise ValueError((path, old, s.count(old)))
    path.write_text(s.replace(old, new))

if mode == 'stage':
    # Verify the exact JNI binary again after Gradle packaging.
    edit(root, '    if a.mode == "verify":', '''    data["lib/arm64-v8a/libalfcombat.so"] = Path("libalfcombat.so").read_bytes()
    if a.mode == "verify":''')
elif mode == 'native':
    base = root/'gpu/shadps4/video_core'
    vk = base/'renderer_vulkan'
    shutil.copyfile(Path(__file__).with_name('combat60.h'), vk/'combat60.h')
    raster = vk/'vk_rasterizer.cpp'
    scheduler = vk/'vk_scheduler.cpp'
    for path in (raster, scheduler):
        path.write_text('#include "combat60.h"\n'+path.read_text())
    anchor = '    const bool vrs_supported = instance.IsUb2VrsSupported();'
    edit(raster, anchor, '''    if (combat60::input) {
        const auto* fragment=pipeline->GetStages()[u32(Shader::SwStage::Fragment)];
        combat60::draw(pipeline->GetGraphicsKey().blend_controls[0].enable, pipeline->Ub2HostSamples(),
                       fragment ? fragment->pgm_hash : 0);
    }
''' + anchor, 2)
    # Reuse the exact draw arguments, including signed base vertex. No batching across
    # render passes or reordering of transparent primitives.
    start = raster.read_text().index('    const bool bind_pipeline = scheduler.ShouldBindGraphicsPipeline(handle);')
    src = raster.read_text()
    call = src.index('    scheduler.RecordPreservingGraphicsBindings([=, this]',start)
    finish = src.index('    });',call)+len('    });')
    normal = src[call:finish]
    assert 'predication.BeginDraw(cmdbuf, zpass_query, pred.predicated, predicate_state);' in normal
    assert 'predication.EndDraw(cmdbuf, zpass_query, pred.predicated, predicate_state);' in normal
    body = normal.split('        const auto draw = [&] {\n')[1].split('\n        };')[0]
    compact = '''    if (!bind_pipeline && !square && !gpu_predicate && !zpass_query) {
        scheduler.RecordPreservingGraphicsBindings([=](vk::CommandBuffer cmdbuf) {
''' + body + '''
        });
    } else {
''' + '\n'.join('    '+line for line in normal.splitlines()) + '\n    }'
    raster.write_text(src[:call]+compact+src[finish:])
    edit(raster, 'void Rasterizer::NoteFrameStart() {', '''void Rasterizer::NoteFrameStart() {
    combat60::frame();''')
    anchor = '    const u64 signal_value = work_semaphore.NextTick();'
    edit(scheduler, anchor, anchor+'''
    if (combat60::input) combat60::counters.submits.fetch_add(1,std::memory_order_relaxed);''')
    cache = base/'texture_cache/texture_cache.cpp'
    edit(cache, '#include "../renderer_vulkan/wait_stats.h"', '#include "../renderer_vulkan/combat60.h"')
    anchor = '            if (waited) alf59::record(wait_ns, recording, deferred_readbacks, stale_readbacks);'
    edit(cache, anchor, anchor+'''
            if (waited && combat60::input)
                combat60::counters.waits.fetch_add(unsigned(wait_ns/1000),std::memory_order_relaxed);''')
elif mode == 'launcher':
    java=root/'android-launcher/app/src/main/java'
    pkg=java/'ro/cobrabm/fexdroid'
    home=java/'com/gow3/android/feature/home/HomeScreen.kt'
    game=pkg/'GameActivity.java'
    pad=pkg/'PadBridge.java'
    (pkg/'CombatFx.java').write_text('''package ro.cobrabm.fexdroid;
final class CombatFx {
    static { System.loadLibrary("alfcombat"); }
    static volatile boolean profiling;
    static native boolean attach(String path);
    static native void press();
    static native int policy(boolean extreme, boolean mods, boolean smoke);
}
''')
    home.write_text(home.read_text().replace("V5.9","V6.0"))
    anchor='                val effects = listOf("patch_disable_ssao"'
    edit(home,anchor,'''                fun saveCombat(values: Map<String,String>) {
                    if (!applyChanges(values)) Toast.makeText(context, R.string.settings_save_failed, Toast.LENGTH_SHORT).show()
                }
                val extremeFx = iniValues["alf_extreme_fx"] == "1"
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Extreme Low Combat FX", Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = extremeFx, enabled = !aotBusy && !pkgInstallBusy,
                        onCheckedChange = { on ->
                            if (on) saveCombat(mapOf("alf_extreme_fx" to "1",
                                "alf_prev_soft" to (iniValues["patch_disable_soft_particles"] ?: "0"),
                                "patch_disable_soft_particles" to "1"))
                            else saveCombat(mapOf("alf_extreme_fx" to "0",
                                "patch_disable_soft_particles" to (iniValues["alf_prev_soft"] ?: "0")))
                        })
                }
                Text("Disables soft particles. With WAD Mods enabled, mutes verified weapon smoke textures. Restart to apply.",
                    color = LauncherColors.textMuted, fontSize = 12.sp)
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Profile attacks • Square / Triangle", Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = iniValues["alf_attack_profile"] == "1", enabled = !aotBusy && !pkgInstallBusy,
                        onCheckedChange = { on -> saveCombat(mapOf("alf_attack_profile" to if (on) "1" else "0")) })
                }
''' + anchor)
    edit(home,'Switch(checked = iniValues["patch_disable_soft_particles"] == "1", enabled = !aotBusy',
         'Switch(checked = iniValues["patch_disable_soft_particles"] == "1", enabled = !extremeFx && !aotBusy')
    edit(game,'                if ("1".equals(setting("alf_combat_fx"))) env.put("GOW3_ALF_COMBAT_FX","1");',
         '''                boolean extreme = "1".equals(setting("alf_extreme_fx"));
                boolean mods = !"0".equals(setting("load_mods")) && !"1".equals(setting("alf_disable_file_mods"));
                int policy = CombatFx.policy(extreme, mods, "1".equals(setting("alf_combat_fx")));
                if ((policy & 1)!=0) env.put("GOW3_ALF_COMBAT_FX","1");
                String marker = BASE+"/alf-attack.bin";
                CombatFx.profiling = "1".equals(setting("alf_attack_profile")) && CombatFx.attach(marker);
                if (CombatFx.profiling) env.put("GOW3_ALF_ATTACK_FILE",marker);
                android.util.Log.i("GoW3","ALF60 policy="+policy+" soft="+setting("patch_disable_soft_particles")+
                    " profile="+CombatFx.profiling);''')
    edit(pad,'    private void write() {','    private int previousAttack;\n    private void write() {')
    anchor='        Set<String> all=new LinkedHashSet<>(keys); all.addAll(virtualKeys);'
    edit(pad,anchor,anchor+'''
        if (CombatFx.profiling) {
            int attacks = (all.contains("square") ? 1 : 0) | (all.contains("triangle") ? 2 : 0);
            if ((attacks & ~previousAttack)!=0) CombatFx.press();
            previousAttack=attacks;
        }''')
else:
    raise ValueError(mode)
