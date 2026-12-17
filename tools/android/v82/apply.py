from pathlib import Path
import sys,shutil,subprocess
here=Path(__file__).resolve().parent
mode,root=sys.argv[1],Path(sys.argv[2])
if mode=='native':
    subprocess.run(['git','apply',str(here/'native.patch')],cwd=root,check=True)
    shutil.copy(here/'alf82.h',root/'gpu/shadps4/video_core/renderer_vulkan')
    sys.exit()
java=root/'android-launcher/app/src/main/java'
home=java/'com/gow3/android/feature/home'
pkg=java/'ro/cobrabm/fexdroid'
shutil.copy(here/'Profile82.kt',home)
p=home/'HomeScreen.kt'
s=p.read_text().replace('V8.1','V8.2')
start=s.index('                val rate = if (iniValues["alf_pace45"]')
end=s.index('            }\n        }\n        if (supportsAot) {',start)
s=s[:start]+'''                Profile82(iniValues,ready) { values ->
                    if (!applyChanges(values)) Toast.makeText(context,R.string.settings_save_failed,Toast.LENGTH_SHORT).show()
                }
'''+s[end:]
start=s.index('            val defaults = mapOf("render_resolution"')
end=s.index('.filterKeys',start)
s=s[:start]+'''            val defaults = (if (ro.cobrabm.fexdroid.GpuDriverManager.useMaliRuntime(context))
                mapOf("render_resolution" to "540p","fps_limit" to "60","async_shaders" to "0","stale_readback" to "0","deferred_readback" to "1")
                else defaults82)'''+s[end:]
s=s.replace('if (!Gow3Ini.write(gow3IniFile(context), effective))', '''val stored82 = if ("fps_limit" in values && "alf82_limit" !in values)
            effective + ("alf82_limit" to if (values["alf_pace45"]=="1") "45" else values.getValue("fps_limit")) else effective
        if (!Gow3Ini.write(gow3IniFile(context), stored82))''').replace('iniValues = iniValues + effective','iniValues = iniValues + stored82')
p.write_text(s)
p=java/'com/gow3/android/data/Gow3Ini.kt'
p.write_text(p.read_text().replace('        val out = mutableListOf<String>()','        updates["vsync"]?.let { pending["vsync"]=it }\n        val out = mutableListOf<String>()'))
p=pkg/'GameActivity.java'
s=p.read_text()
anchor='                env.put("GOW3_ALF_FPS",target70);'
assert s.count(anchor)==1
s=s.replace(anchor,anchor+'''
                for (String name82 : new String[]{"limit","min","max","mode","upload","pool","pacing","dynamic","smooth","relief","low"}) {
                    String val82=setting("alf82_"+name82);
                    if (val82!=null && val82.matches("[0-9]{1,3}"))
                        env.put("ALF82_"+name82.toUpperCase(java.util.Locale.ROOT),val82);
                }
                if (!env.containsKey("ALF82_LIMIT")) env.put("ALF82_LIMIT",target70);
                String q82=setting("frames_queued");
                env.put("ALF82_QUEUE",q82!=null && q82.matches("[0-4]")?q82:"2");
                if ("4".equals(q82)) env.put("GOW3_PRESENT_BUFFERS","4");
                String workers82=setting("alf82_workers"),copy82=setting("alf82_copy");
                if (workers82!=null && workers82.matches("[1-4]")) env.put("GOW3_GPU_COMPILER_WORKERS",workers82);
                if (copy82!=null && copy82.matches("[1-4]")) env.put("GOW3_COPY_THREADS",copy82);
                env.put("GOW3_PIPELINE_CACHE","0".equals(setting("alf82_cache"))?"0":"1");
                if (android.os.Build.VERSION.SDK_INT>=29) {
                    android.os.PowerManager pm82=getSystemService(android.os.PowerManager.class);
                    if (pm82!=null) env.put("ALF82_THERMAL",Integer.toString(pm82.getCurrentThermalStatus()));
                }''')
s=s.replace('                    String line; while ((line=r.readLine())!=null) {','''                    out.println("ALF82_SETTINGS queue="+setting("frames_queued")+" limit="+setting("alf82_limit")+" resolution="+setting("render_resolution")+" msaa_request="+setting("patch_msaa_1x"));
                    out.println("ALF82_COMBAT_FX requested="+setting("alf_extreme_fx")+" mods_requested="+setting("load_mods"));
                    String line; while ((line=r.readLine())!=null) {
                        if(line.startsWith("AOT: validated ARM64 cache")) out.println("ALF82_AOT_CACHE validated=1");''')
p.write_text(s)
p=pkg/'PerfHudOverlay.java'
s=p.read_text().replace('    void alfLog(String line) {','''    private volatile String queue82="", times82="", memory82="";
    private static String field82(String line,String key) {
        int i=line.indexOf(" "+key+"=");
        if(i<0)return "N/A";
        int start=i+key.length()+2, end=line.indexOf(' ',start);
        return line.substring(start,end<0?line.length():end);
    }
    void alfLog(String line) {
        if(line.startsWith("ALF82_QUEUE "))queue82="Queue "+field82(line,"effective")+" peak "+field82(line,"peak")+" wait µs "+field82(line,"wait_us");
        if(line.startsWith("ALF82_FRAME_PACING "))times82="Avg "+field82(line,"fps")+" P95/99 µs "+field82(line,"p95_us")+"/"+field82(line,"p99_us");
        if(line.startsWith("ALF82_TEXTURE_POOL frames="))memory82="Pressure "+field82(line,"pressure")+" alloc/reuse "+field82(line,"alloc")+"/"+field82(line,"reuse");''')
s=s.replace('    void alfReset() {','    void alfReset() {\n        queue82=times82=memory82="";').replace('new String[7]','new String[10]').replace('        return alfDisplay;', '''        alfDisplay[7]=queue82; alfDisplay[8]=times82; alfDisplay[9]=memory82;
        return alfDisplay;''').replace('lineH*9','lineH*(queue82.isEmpty()?9:12)')
p.write_text(s)
tests=java.parents[1]/'test/java/com/gow3/android/feature/home'
tests.mkdir(parents=True,exist_ok=True)
shutil.copy(here/'Profile82Test.kt',tests)
