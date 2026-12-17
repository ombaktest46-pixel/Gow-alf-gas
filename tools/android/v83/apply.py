from pathlib import Path
import shutil
import subprocess
import sys

here = Path(__file__).resolve().parent
mode, root = sys.argv[1], Path(sys.argv[2])
if mode == "native":
    subprocess.run(["git", "apply", str(here / "native.patch")], cwd=root, check=True)
    shutil.copy(here / "pm4_83.h", root / "gpu/shadps4/video_core/amdgpu")
    sys.exit()
assert mode == "launcher"
java = root / "android-launcher/app/src/main/java"
home = java / "com/gow3/android/feature/home"
pkg = java / "ro/cobrabm/fexdroid"
shutil.copy(here / "Scale83.java", pkg)
def change(path, old, new):
    s = path.read_text()
    if s.count(old) != 1:
        raise ValueError((path, old))
    path.write_text(s.replace(old, new))

p = home / "HomeScreen.kt"
p.write_text(p.read_text().replace("ALF V8.2","ALF V8.3"))
p = home / "Profile82.kt"
change(p, '"alf81_trace" to "0"', '"alf83_resolution" to "0","alf81_trace" to "0"')
change(p, "val map=input.trim()", 'val map=mapOf("alf83_resolution" to "0") + input.trim()')
change(p, "Custom dimensions, dynamic scale, forced samples and draw distance lack validated game patches.",
       "Live resizing, forced samples and draw distance lack validated game patches.")
change(p, '            pick("MSAA', '''            toggle("Adaptive resolution on next launch • 360p–540p","alf83_resolution")
            Text("Select 360p, 424p, 480p or 540p. Sustained load changes one step on the next game launch.")
            pick("MSAA''')
p = pkg / "GameActivity.java"
change(p, '            final long launchTime=System.currentTimeMillis();', '''            final long launchTime=System.currentTimeMillis();
            final android.content.SharedPreferences scalePrefs=getSharedPreferences("alf83_scale",MODE_PRIVATE);
            final boolean adaptive83="1".equals(setting("alf83_resolution"));
            String proposed=scalePrefs.getString("next","");
            if (adaptive83 && scalePrefs.getString("from","").equals(setting("render_resolution")) &&
                ("360p".equals(proposed)||"424p".equals(proposed)||"480p".equals(proposed)||"540p".equals(proposed))) {
                com.gow3.android.data.Gow3Ini.INSTANCE.write(new File(BASE,"gow3.ini"),
                        java.util.Collections.singletonMap("render_resolution",proposed));
            }
            scalePrefs.edit().remove("next").remove("from").apply();
            final String current83=setting("render_resolution");
            final Scale83 advisor83=new Scale83();''')
change(p, '                String q82=setting("frames_queued");', '''                if ("1".equals(setting("alf83_resolution"))) env.put("ALF83_RESOLUTION","1");
                String q82=setting("frames_queued");''')
change(p, '                        if(perfHud!=null) perfHud.alfLog(line);', '''                        if (adaptive83 && line.startsWith("ALF83_SCALE vote=")) {
                            String next=advisor83.observe(current83,line.endsWith("=-1")?-1:line.endsWith("=1")?1:0);
                            if (next!=null) {
                                scalePrefs.edit().putString("next",next).putString("from",current83).apply();
                                out.println("ALF83_RESOLUTION current="+current83+" next_launch="+next);
                            }
                        }
                        if(perfHud!=null) perfHud.alfLog(line);''')
change(p,'setDetail(graphicsItem,displayResolution+" · "+limit+" FPS");','''String limit83=setting("alf82_limit");
        if(limit83!=null && !limit83.isEmpty()) limit=limit83;
        setDetail(graphicsItem,displayResolution+" · "+("0".equals(limit)?"extra cap off":limit+" FPS"));''')
p=pkg/'PerfHudOverlay.java'
change(p,'        if (line.startsWith("Mods: load_mods="))', '''        if (line.startsWith("ALF_WAD_MOUNT count=") && alfMounted>=0)
            alfMods="WAD mounted "+alfMounted;
        if (line.startsWith("Mods: load_mods="))''')
change(p,'(alfMounted<0 ? "0"', '(alfMounted<0 ? "N/A"')
change(p,'queue82=times82=memory82="";','queue82=times82=memory82=low83="";')
change(p,'private volatile String queue82=', 'private volatile String low83="";\n    private volatile String queue82=')
change(p,'        if(line.startsWith("ALF82_QUEUE "))','''        if(line.startsWith("ALF83_FLIPS "))low83=" 1% low "+field82(line,"low_fps");
        if(line.startsWith("ALF82_QUEUE "))''')
change(p,'alfDisplay[8]=times82;', 'alfDisplay[8]=times82+low83;')
