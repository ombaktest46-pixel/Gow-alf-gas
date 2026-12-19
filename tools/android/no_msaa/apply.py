from pathlib import Path
import sys, subprocess, shutil, os
variant = os.environ.get("ALF4_VARIANT","lab")
assert variant in ("test","lab")

here = Path(__file__).resolve().parent
mode, root = sys.argv[1], Path(sys.argv[2])
if mode == 'native':
    subprocess.run(['git','apply',str(here/'native.patch')],cwd=root,check=True)
    shutil.copy(here/'no_msaa.h',root/'gpu/shadps4/video_core/amdgpu')
    shutil.copy(here/'warm_slot.h',root/'gpu/shadps4/video_core/renderer_vulkan')
    subprocess.run(['git','apply',str(here/'exp2.patch')],cwd=root,check=True)
    shutil.copy(here/"exp3.h",root/"gpu/shadps4/video_core/renderer_vulkan")
    subprocess.run(["git","apply",str(here/"exp3.patch")],cwd=root,check=True)
    subprocess.run(["git","apply",str(here/"stability4.patch")],cwd=root,check=True)
    if variant=="lab":
        shutil.copy(here/"ultra.h",root/"gpu/shadps4/video_core/renderer_vulkan")
        subprocess.run(["git","apply",str(here/"ultra.patch")],cwd=root,check=True)
        subprocess.run(["git","apply",str(here/"absolute.patch")],cwd=root,check=True)
        shutil.copy(here/"cost51.h",root/"gpu/shadps4/video_core/renderer_vulkan")
        subprocess.run(["git","apply",str(here/"fix51.patch")],cwd=root,check=True)
        subprocess.run([sys.executable,str(here/"full53.py"),str(root)],check=True)
        shutil.copy(here/"upload57.h",root/"gpu/shadps4/video_core/renderer_vulkan")
        subprocess.run([sys.executable,str(here/"upload57.py"),str(root)],check=True)
        subprocess.run([sys.executable,str(here/"cpu58.py"),str(root)],check=True)
        subprocess.run([sys.executable,str(here/"perf59.py"),str(root)],check=True)
        shutil.copy(here/"queue60.h",root/"gpu/shadps4/video_core/renderer_vulkan")
        subprocess.run([sys.executable,str(here/"stable60.py"),str(root)],check=True)
        shutil.copy(here/"residency61.h",root/"gpu/shadps4/video_core/renderer_vulkan")
        subprocess.run([sys.executable,str(here/"memory61.py"),str(root)],check=True)
    sys.exit()
assert mode == 'launcher'
java=root/'android-launcher/app/src/main/java'
home=java/'com/gow3/android/feature/home'
pkg=java/'ro/cobrabm/fexdroid'
for path in java.rglob('*'):
    if path.suffix not in ('.java','.kt'): continue
    src=path.read_text()
    if 'com.gow3.android.bionic.ub2' in src:
        path.write_text(src.replace('com.gow3.android.bionic.ub2','com.gow3.android.bionic.nomsa83exp61'+variant))

def edit(p,old,new):
    src=p.read_text()
    assert src.count(old)==1,(p,old)
    p.write_text(src.replace(old,new))

p=home/'Profile82.kt'
edit(p,'    "patch_msaa_1x" to if(i<3) "1" else "0",','')
edit(p,'    "alf83_resolution" to "0"', '    "alf_msaa" to "2","alf83_resolution" to "0"')
edit(p,'    "frames_queued" to "1 2 3 4 0"', '    "alf_msaa" to "0 1 2","frames_queued" to "1 2 3 4 0"')
edit(p,'    val map=mapOf("alf83_resolution" to "0") + input.trim().lines().drop(1).associate { it.substringBefore(\'=\') to it.substringAfter(\'=\') }','''    val old=input.trim().lines().drop(1).associate { it.substringBefore('=') to it.substringAfter('=') }
    val map=mapOf("alf83_resolution" to "0","alf_msaa" to (old["patch_msaa_1x"] ?: "2")) + (old-"patch_msaa_1x")''')
edit(p,'            pick("MSAA • required 2x passes can remain","patch_msaa_1x",names="Original|Request 1x")','''            Text("Permanent NoMSAA • verified CUSA01715 builds. See HUD for actual samples.")''')
edit(p,'Live resizing, forced samples and draw distance','Live resizing and draw distance')
edit(p,'    val values=defaults82+ini','    val values=defaults82+ini')
p=home/'HomeScreen.kt'
src=p.read_text()
a=src.index('                Row(verticalAlignment = Alignment.CenterVertically) {\n                    Text("MSAA 1x (guest patch)"')
b=src.index('                Row(',a+22)
p.write_text((src[:a]+src[b:]).replace('"patch_msaa_1x" to "1", ','').replace('ALF V8.3 ·','ALF 8.3 NoMSAA EXP6.1 ·'))
p=java/'com/gow3/android/data/LaunchParams.kt'
src=p.read_text()
a=src.index('        LaunchParam(\n            key = "patch_msaa_1x"')
b=src.index('        LaunchParam(',a+20)
p.write_text(src[:a]+src[b:])
p=java/'com/gow3/android/feature/mods/ModsScreen.kt'
edit(p,'    PatchOption("patch_msaa_1x", R.string.param_ub2_msaa),','')
for name in ('SettingsDialog.java','GameActivity.java'):
    p=pkg/name
    src=p.read_text().replace('setting("patch_msaa_1x")','setting("alf_msaa")')
    p.write_text(''.join(l for l in src.splitlines(keepends=True) if 'msaa1x' not in l))
p=pkg/'PerfHudOverlay.java'
edit(p,'    void alfLog(String line) {','''    private volatile String msCount="MSAA awaiting passes",msOps="",msTime="GPU N/A";
    void alfLog(String line) {
        if (line.startsWith("ALF83_MSAA ")) {
            String request=field82(line,"requested");
            msCount=("2".equals(request)?"Extreme":"1".equals(request)?"Safe":"Original")+
                " max G/E "+field82(line,"guest_max")+"/"+field82(line,"effective_max")+
                " C/D/P "+field82(line,"color_max")+"/"+field82(line,"depth_max")+"/"+field82(line,"raster_max");
            msOps="Conv "+field82(line,"converted")+" Resolve "+field82(line,"resolves")+
                " Fallback "+field82(line,"fallback")+" "+field82(line,"reason");
        }
        if (line.startsWith("ALF82_GPU ")) msTime="GPU interval "+field82(line,"gpu_interval_ms_avg")+" ms";''')
edit(p,'        queue82=times82=memory82=low83="";','''        msCount="MSAA awaiting passes";msOps="";msTime="GPU N/A";
        queue82=times82=memory82=low83="";''')
edit(p,'new String[10]','new String[13]')
edit(p,'        return alfDisplay;','''        alfDisplay[10]=msCount; alfDisplay[11]=msOps; alfDisplay[12]=msTime;
        return alfDisplay;''')
edit(p,'lineH*(queue82.isEmpty()?9:12)','lineH*15')
edit(home/'Profile82.kt','"alf81_trace" to "0"','"alf81_trace" to "1"')
edit(home/'HomeScreen.kt',', "patch_msaa_1x" to "1",',',')
edit(home/'Profile82.kt','toggle("Async shaders","async_shaders");','')
p=home/'HomeScreen.kt'
src=p.read_text()
a=src.index('                Row(verticalAlignment = Alignment.CenterVertically) {\n                    Text("Async shaders"')
b=src.index('                HomeAction("Low effects preset',a)
p.write_text(src[:a]+'''                HomeAction("Restore EXP6.1 scheduling (sync / queue 2)", iconRes = R.drawable.ic_tune,
                    enabled = !aotBusy && !pkgInstallBusy) {
                    update(mapOf("async_shaders" to "0", "frames_queued" to "2", "alf82_low" to "0"))
                }
'''+src[b:])

if variant=="lab":
    exec((here/'lab.py').read_text())
