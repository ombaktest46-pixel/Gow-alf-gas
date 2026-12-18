# EXP5 launcher overlay. One canonical texture value reaches the child process.
p=home/'Profile82.kt'
p.write_text(p.read_text().replace("alf_very_low_texture","alf51_texture"))
edit(p,'internal val defaults82 = preset82(1) + mapOf(','''private val labDefaults = mapOf(
    "alf4_boss" to "0","alf4_titan" to "0","alf4_world" to "0",
    "alf4_hero" to "0","alf4_enemy" to "0","load_mods" to "1","alf_disable_file_mods" to "0",
    "alf_combat_fx" to "0","alf_ambient_fx" to "0","alf_sampler_cache" to "1",
    "alf56_wad_full" to "1","alf59_helper" to "0","alf59_gpu_profile" to "0","alf59_throughput" to "0")
internal val defaults82 = preset82(0) + labDefaults + mapOf(
    "alf51_texture" to "4","alf4_boss" to "1","alf4_titan" to "1","alf4_world" to "1",
    "alf4_hero" to "1","alf4_enemy" to "1","alf_extreme_fx" to "0",
    "alf_combat_fx" to "1","alf_ambient_fx" to "1",''')
edit(p,'val map=mapOf("alf83_resolution"', 'val legacy=labDefaults+mapOf("alf83_resolution"')
edit(p,'    require(map.keys==defaults82.keys)','''    val map=(legacy-"alf4_mip"-"alf_very_low_texture")+mapOf("alf_msaa" to "2","async_shaders" to "0",
        "alf51_texture" to (legacy["alf51_texture"] ?: if(legacy["alf4_mip"]=="1") "3" else legacy.getValue("alf_very_low_texture")))
    require(map.keys==defaults82.keys)''')
edit(p,'"alf51_texture" to "0 1 2"','"alf51_texture" to "0 1 2 3 4"')
edit(p,'names="Original|Very Low|Extreme Low"','names="Original|Low mip 2|Extreme Low mip 4|Ultra Low mip 5|Absolute Low mip 7"')
edit(p,'val tabs=listOf("General",','val tabs=listOf("Absolute Low","General",')
edit(p,'mutableStateOf("General")','mutableStateOf("Absolute Low")')
edit(p,'    Text("Changes apply on the next game launch. Swipe for more options.")','''    Button(enabled=enabled,onClick={
        if(ro.cobrabm.fexdroid.AlfCpuAffinity.select(ctx,255)) apply82(defaults82)
        else note("Could not save CPU selection")
    }) { Text("Apply FULL GAME ABSOLUTE LOW") }
    Text("360p • 60 Hz • queue 2 • restart game to apply")
    Text(if(defaults82.all { ini[it.key]==it.value }) "Full Game Absolute Low settings saved (runtime verification required)" else "Custom settings")''')
edit(p,'ALF SD870 Gameplay Performance • 540p / 60 • 2 frames','FULL GAME ABSOLUTE LOW • 360p / 60 • 2 frames')
edit(p,'AlfCpuAffinity.select(ctx,0)','AlfCpuAffinity.select(ctx,if(it==0) 255 else 0)')
edit(p,'defaults82+preset82(0)','defaults82+labDefaults+preset82(0)')
edit(p,'apply82(preset82(it))','apply82(preset82(it)+labDefaults.filterKeys { k -> k.startsWith("alf4_") })')
edit(p,'        "Effects" -> {','''        "Absolute Low" -> {
            pick("Scene texture policy","alf51_texture",names="Original|Low mip 2|Extreme Low mip 4|Ultra Low mip 5|Absolute Low mip 7")
            Text("Mip targets 2 / 4 / 5 / 7. WAD catalog is independent; WAD changes remain hash-verified.")
            buttons(listOf("WAD mods off","WAD mods on"),if(values["load_mods"]=="1" && values["alf_disable_file_mods"]=="0") 1 else 0) {
                apply82(mapOf("load_mods" to it.toString(),"alf_disable_file_mods" to (1-it).toString()))
            }
            toggle("Boss materials","alf4_boss")
            toggle("Titan materials","alf4_titan")
            toggle("Environment materials","alf4_world")
            toggle("Full verified WAD catalog (independent of mip)","alf56_wad_full")
            toggle("Hero materials","alf4_hero")
            toggle("Enemy materials","alf4_enemy")
            val soft = values["patch_disable_soft_particles"]=="1"
            val smoke = values["alf_extreme_fx"]=="1" || values["alf_combat_fx"]=="1"
            val ambient = values["alf_ambient_fx"]=="1"
            val level = when {
                !soft && !smoke && !ambient -> 0
                soft && !smoke && !ambient -> 1
                soft && smoke && !ambient -> 2
                soft && smoke && ambient -> 3
                else -> -1
            }
            Text("Combat FX preset • also controls decorative brazier FX")
            buttons(listOf("Original","Low","Extreme Low","Ultra Low"),level) { i ->
                apply82(mapOf("patch_disable_soft_particles" to if(i>0) "1" else "0",
                    "alf_extreme_fx" to "0","alf_combat_fx" to if(i>=2) "1" else "0",
                    "alf_ambient_fx" to if(i==3) "1" else "0"))
            }
            if (values["alf_extreme_fx"]=="1") Text("Select a preset to replace the legacy Extreme FX override.")
            else {
                toggle("Disable soft particles","patch_disable_soft_particles")
                toggle("Mute two weapon smoke textures","alf_combat_fx")
            }
            toggle("Mute two decorative steam / spark textures","alf_ambient_fx")
            Text("Unavailable • Titan mesh LOD, draw distance, object removal, animation edits and percentage particle removal. No verified data for independent blood, trails, explosions, dust, debris, haze, water reflections or distortion.")
            Text("For verified shadow, bloom, blur and SSAO patches, see Effects. Choose each independently.")
        }
        "Effects" -> {''')
edit(p,'    if ("alf82_limit" !in edits) return edits','''    if (edits.size==1 && edits["alf51_texture"]=="4")
        return edits + defaults82.filterKeys { it.startsWith("alf4_") || it=="load_mods" || it=="alf_disable_file_mods" }
    if ("alf82_limit" !in edits) return edits''')
p=home/'HomeScreen.kt'
src=p.read_text()
row='                Row(verticalAlignment = Alignment.CenterVertically)'
start=src.rindex(row,0,src.index('Text("Very Low Texture (minimum mip 2)"'))
end=src.rindex(row,0,src.index('Text("Original renderer texture LOD"'))
p.write_text(src[:start]+src[end:])
edit(p,'"alf_very_low_texture" to "2", ','')
edit(p,'V8.2   /   NATIVE ENGINE','EXP5.9   /   ABSOLUTE LOW')
edit(p,'            val defaults = (if (ro.cobrabm.fexdroid.GpuDriverManager.useMaliRuntime(context))','''            val fresh = "frames_queued" !in iniValues && "alf_msaa" !in iniValues &&
                !ro.cobrabm.fexdroid.GpuDriverManager.useMaliRuntime(context)
            if (fresh) ro.cobrabm.fexdroid.AlfCpuAffinity.select(context,255)
            val defaults = (if (ro.cobrabm.fexdroid.GpuDriverManager.useMaliRuntime(context))''')
edit(p,'else defaults82).filterKeys { iniValues[it].isNullOrBlank() }','else defaults82).filterKeys { fresh || iniValues[it].isNullOrBlank() }')
# Don't allow stale duplicate INI entries to override a successful save.
p=java/'com/gow3/android/data/Gow3Ini.kt'
edit(p,"val lines = try {","val lines: List<String> = try {")
edit(p,'            if (key != null && pending.containsKey(key)) {','''            if (key != null && key in updates && key !in pending) continue
            if (key != null && pending.containsKey(key)) {''')
p=pkg/'GameActivity.java'
shutil.copy(here/'Texture51.java',pkg)
edit(p,'                if ("1".equals(level) || "2".equals(level)) env.put("GOW3_ALF_VERY_LOW_TEXTURE",level);','')
edit(p,'                String level=setting("alf_very_low_texture");','''                Texture51.configure(env, setting("alf51_texture"));
                env.put("ALF56_WAD_FULL","0".equals(setting("alf56_wad_full"))?"0":"1");
                if ((plan70 & 4)!=0) env.put("ALF51_COST_PATH",BASE+"/slow-pipelines-51.bin");
                for (String group : new String[]{"BOSS","TITAN","WORLD","HERO","ENEMY"}) {
                    if (mods && "1".equals(setting("alf4_"+group.toLowerCase(java.util.Locale.ROOT))))
                        env.put("ALF4_"+group,"1");
                }''')
edit(p,'if ("1".equals(setting("alf_ambient_fx")))','if (mods && "1".equals(setting("alf_ambient_fx")))')
edit(p,'out.println("ALF82_COMBAT_FX requested="+setting("alf_extreme_fx")+" mods_requested="+setting("load_mods"));','''out.println("ALF82_COMBAT_FX requested="+
                        (("1".equals(setting("alf_extreme_fx")) || "1".equals(setting("alf_combat_fx")))?"1":"0")+
                        " ambient="+setting("alf_ambient_fx")+" load="+setting("load_mods")+" disabled="+setting("alf_disable_file_mods"));
                    out.println("ALF5_REQUEST texture="+setting("alf51_texture")+" boss="+setting("alf4_boss")+
                        " titan="+setting("alf4_titan")+" hero="+setting("alf4_hero")+" enemy="+setting("alf4_enemy")+" world="+setting("alf4_world"));''')
p=pkg/'PerfHudOverlay.java'
edit(p,'    void alfReset() {','''    private volatile String labMip="Mip policy pending", labWad="WAD pending", labBytes="";
    private int boss5,titan5,verified5;
    private long saved5;
    void alfReset() {
        boss5=titan5=verified5=0; saved5=0; labMip="Mip policy pending"; labWad="WAD pending"; labBytes="";''')
edit(p,'    void alfLog(String line) {','''    void alfLog(String line) {
        if (line.startsWith("ALF_EXP4_MIP ")) labMip=("1".equals(field82(line,"absolute"))?"Absolute":"Ultra")+
            " clamp "+field82(line,"max_clamp")+" binds "+field82(line,"bound")+" 5+ "+field82(line,"mip5plus");
        if (line.startsWith("ALF_EXP4_WAD verified=")) {
            try {
                int n=Integer.parseInt(field82(line,"textures"));
                saved5+=Long.parseLong(field82(line,"saved"));
                if (line.contains("group=BOSS ")) boss5+=n;
                if (line.contains("group=TITAN ")) titan5+=n;
                verified5++;
            } catch (NumberFormatException ignored) { labWad="WAD data unavailable"; }
        }
        if (line.startsWith("ALF_WAD_MOUNT count="))
            labWad="WAD mounts "+field82(line,"count")+" built "+verified5+" B/T "+boss5+"/"+titan5+" saved "+(saved5/1048576)+" MiB";
        if (line.startsWith("ALF82_TEXTURE_POOL frames=")) labBytes=" upload B "+field82(line,"upload_mip_bytes");''')
edit(p,'new String[13]','new String[15]')
edit(p,'        return alfDisplay;','''        alfDisplay[13]=labMip+labBytes;
        alfDisplay[14]=labWad;
        return alfDisplay;''')
edit(p,'lineH*15','lineH*17')
p=root/'android-launcher/app/src/test/java/com/gow3/android/feature/home/Profile82Test.kt'
edit(p,'    @Test fun independentSettings()',r'''    @Test fun absoluteProfile() {
        val f=File.createTempFile("exp5",".ini")
        try {
            f.writeText("alf51_texture=1\nalf51_texture=2\n")
            check(Gow3Ini.write(f,defaults82))
            check(Gow3Ini.write(f,mapOf("alf_very_low_texture" to "2")))
            val env=mutableMapOf("GOW3_ALF_VERY_LOW_TEXTURE" to "2")
            val saved=Gow3Ini.read(f)
            val selected=changes82(emptyMap(),mapOf("alf51_texture" to "4"))
            check(selected["load_mods"]=="1" && selected["alf4_hero"]=="1" && selected["alf4_enemy"]=="1")
            check(saved["alf51_texture"]=="4" && saved["render_resolution"]=="360p")
            check(saved["frames_queued"]=="2" && saved["alf82_limit"]=="60")
            for(k in listOf("alf4_boss","alf4_titan","alf4_world","alf4_hero","alf4_enemy","load_mods","alf_combat_fx","alf_prewarm")) check(saved[k]=="1")
            for(i in 0..4) {
                val m=defaults82+("alf51_texture" to i.toString())
                val data=m.entries.joinToString("\n","ALF82\n"){it.key+"="+it.value}
                check(parse82(data)==m)
                val old=data.replace("alf51_texture","alf_very_low_texture")
                check(parse82(old)==m)
                check(parse82(old+"\nalf4_mip=1")["alf51_texture"]=="3")
                check(parse82(data+"\nalf_very_low_texture=2\nalf4_mip=1")==m)
                ro.cobrabm.fexdroid.Texture51.configure(env,m["alf51_texture"])
                check(env["ALF51_TEXTURE"]==i.toString())
                check(env["GOW3_ALF_VERY_LOW_TEXTURE"]==if(i in 1..2) i.toString() else null)
                check(("ALF4_MIP" in env)==(i>=3) && ("ALF5_ABSOLUTE" in env)==(i==4))
            }
        } finally { f.delete() }
    }
    @Test fun independentSettings()''')
edit(pkg/'PerfHudOverlay.java','    private int boss5,titan5,verified5;', '''    private final java.util.concurrent.ConcurrentHashMap<String,String> built5=new java.util.concurrent.ConcurrentHashMap<>();
    private final java.util.Set<String> read5=java.util.concurrent.ConcurrentHashMap.newKeySet();
    private int boss5,titan5,verified5;''')
edit(pkg/'PerfHudOverlay.java','        boss5=titan5=verified5=0;', '        built5.clear(); read5.clear(); boss5=titan5=verified5=0;')
edit(pkg/'PerfHudOverlay.java','                verified5++;','''                built5.put(field82(line,"verified").toUpperCase(java.util.Locale.ROOT),field82(line,"size"));
                verified5++;''')
edit(pkg/'PerfHudOverlay.java','                    alfWad=String.format','''                    String normalized5=name.toUpperCase(java.util.Locale.ROOT);
                    if (alfMounted>0 && stats.group(2).equals(built5.get(normalized5))) read5.add(normalized5);
                    alfWad=String.format''')
edit(pkg/'PerfHudOverlay.java','alfDisplay[14]=labWad;', 'alfDisplay[14]=labWad+" read "+read5.size();')

# Independent controls in the existing Effects and HUD tabs. HUD preference is UI-only.
p=home/'Profile82.kt'
edit(p,'            toggle("Reduce verified weapon smoke with WAD mods","alf_extreme_fx")','''            toggle("Reduce verified weapon smoke","alf_combat_fx")
            toggle("Reduce verified decorative steam and sparks","alf_ambient_fx")
            toggle("Legacy extreme FX override","alf_extreme_fx")
            Button(enabled=enabled,onClick={apply82(off82.associateWith{"1"}+mapOf(
                "alf_extreme_fx" to "0","alf_combat_fx" to "1","alf_ambient_fx" to "1",
                "load_mods" to "1","alf_disable_file_mods" to "0"))}) { Text("Minimum verified effects") }
            Text("Emitter count, trails, blood, destruction, mesh and reflection overrides are not verified.")''')
edit(p,'        "HUD" -> toggle("Queue, frame times and memory diagnostics","alf81_trace")','''        "HUD" -> {
            val hudPrefs=ctx.getSharedPreferences("gow3",0)
            var complete by remember { mutableStateOf(hudPrefs.getBoolean("alf54_hud_complete",false)) }
            Text("Performance HUD layout")
            buttons(listOf("Simple","Complete"),if(complete) 1 else 0) { i ->
                complete=i==1
                hudPrefs.edit().putBoolean("alf54_hud_complete",complete).apply()
            }
            Text("Simple: FPS only. Complete: compact benchmark metrics. Tap the HUD in game to switch.")
            toggle("Queue, frame times and memory diagnostics","alf81_trace")
        }''')
p=pkg/'PerfHudOverlay.java'
edit(p,'    private String[] alfRows() {','''    private boolean complete54() { return prefs.getBoolean("alf54_hud_complete",false); }
    private String[] alfRows() {
        if (!complete54()) return new String[0];''')
edit(p,'lineH*17+padPx*3','lineH*(complete54()?17:2)+padPx*3')
edit(p,'    private boolean dragging;','    private boolean dragging;\n    private float tapX54,tapY54;')
edit(p,'                dragging = true;\n                grabDx','                dragging = true;\n                tapX54=e.getX(); tapY54=e.getY();\n                grabDx')
edit(p,'                // Dragging snaps to one of the nine user-requested anchor points.','''                if (Math.abs(e.getX()-tapX54)<8*density && Math.abs(e.getY()-tapY54)<8*density) {
                    prefs.edit().putBoolean("alf54_hud_complete",!complete54()).apply();
                    updateMetrics(); alignToAnchor(); invalidate(); return true;
                }
                // Dragging snaps to one of the nine user-requested anchor points.''')

# Keep the 60 Hz guest clock and the 60 FPS default. Add an explicit smooth 30 preset.
p=home/'Profile82.kt'
edit(p,'            var custom by remember { mutableStateOf("") }','''            Button(enabled=enabled,onClick={
                if (!com.gow3.android.data.FrameGenStorage(ctx).setMultiplier(0)) note("Could not disable frame generation; preset not applied")
                else apply82(mapOf(
                "alf82_limit" to "30","alf82_dynamic" to "0","frames_queued" to "2",
                "alf82_pacing" to "1","alf82_smooth" to "1","alf82_low" to "0",
                "alf82_cache" to "1","alf_prewarm" to "1","async_shaders" to "0",
                "deferred_readback" to "1","stale_readback" to "0",
                "alf82_upload" to "0","alf82_pool" to "16","alf56_wad_full" to "1",
                "alf4_hero" to "1","alf4_enemy" to "1","alf4_boss" to "1","alf4_titan" to "1","alf4_world" to "1",
                "load_mods" to "1","alf_disable_file_mods" to "0"))}) { Text("Smooth 30 FPS • SD870 (FG off)") }
            Text("Smooth 30 disables Bloodframe, uses adaptive 8–32 MiB host-copy waves and a 16 MiB retired-image pool. Keep shader cache. Required texture uploads are never dropped.")
            var custom by remember { mutableStateOf("") }''')
# Replace only rendering/measurement of the existing HUD; leave anchor and input logic intact.
p=pkg/'PerfHudOverlay.java'
s=p.read_text()
s=s.replace('textPx = 12f * density;', 'textPx = 10.5f * density;').replace('lineH = textPx * 1.35f;', 'lineH = textPx * 1.16f;').replace('padPx = 6f * density;', 'padPx = 3f * density;')
a=s.index('    private void updateMetrics() {')
b=s.index('    private void alignToAnchor()',a)
s=s[:a]+'''    private volatile String benchAvg55="N/A", benchLow55="N/A";
    private volatile String benchRam55="N/A", benchBat55="N/A";
    private static final int[] BENCH_COLORS55={0xff77bd75,0xff75b8e8,0xff75b8e8,
        0xffe1bd6e,0xffd9a8a1,0xffd9a8a1,0xffd9a8a1};
    private String gpuClock55() {
        return alfClock.startsWith("GPU CLK ") ? alfClock.substring(8).replace(" MHz","MHz") : "N/A";
    }
    private String cpuClock55() {
        if(!alfCpuClock.startsWith("CPU7 ") || !alfCpuClock.contains("/")) return "N/A";
        return alfCpuClock.substring(5,alfCpuClock.indexOf('/'))+"MHz";
    }
    private String[] benchmark55() {
        final String gpu=snapGpu!=null?snapGpu:"N/A";
        final String cpu=snapCpu!=null?snapCpu:"N/A";
        final String fps=snapFps>0?snapFps+" FPS":"N/A";
        final String ms=snapFps>0?String.format(java.util.Locale.US,"%.1f ms",1000.0/snapFps):"N/A";
        final android.view.Display display=getDisplay();
        final String hz=display!=null?Math.round(display.getRefreshRate())+"Hz":"N/A";
        final String framegen=snapFpsSegment;
        return new String[]{
            "GPU|"+gpu+"    "+gpuClock55(),
            "CPU|"+cpu+"    "+cpuClock55(),
            "RAM|"+benchRam55,
            "BAT|"+benchBat55,
            "FPS|"+(framegen!=null?framegen:fps)+"   "+ms+"   "+hz,
            "AVG|"+benchAvg55,
            "1%LOW|"+benchLow55
        };
    }
    private float labelWidth55() { return pText.measureText("1%LOW  "); }
    private void updateMetrics() {
        float widest=pText.measureText(fpsText());
        int rows=1;
        if(complete54()) {
            String[] data=benchmark55();
            rows=data.length;
            widest=0;
            for(String row:data) {
                int sep=row.indexOf('|');
                widest=Math.max(widest,labelWidth55()+pText.measureText(row.substring(sep+1)));
            }
        }
        float available=Math.max(1f,getWidth()-marginPx*2);
        hudRect.set(0,0,Math.min(available,widest+padPx*2),lineH*rows+padPx*2);
    }
'''+s[b:]
a=s.index('    @Override protected void onDraw(Canvas c) {')
b=s.index('    @Override public boolean onTouchEvent',a)
s=s[:a]+'''    @Override protected void onDraw(Canvas c) {
        super.onDraw(c);
        if(getWidth()<=0 || getHeight()<=0) return;
        updateMetrics();
        if(!dragging) alignToAnchor();
        c.save();
        c.translate(hudX,hudY);
        c.clipRect(0,0,hudRect.width(),hudRect.height());
        pText.setTypeface(Typeface.create(Typeface.MONOSPACE,Typeface.BOLD));
        pText.setShadowLayer(1.5f*density,0,0,Color.BLACK);
        float y=padPx+lineH*0.82f;
        if(!complete54()) {
            pText.setColor(0xffeeeeee);
            c.drawText(fpsText(),padPx,y,pText);
        } else {
            String[] rows=benchmark55();
            for(int i=0;i<rows.length;i++) {
                String row=rows[i]; int sep=row.indexOf('|');
                pText.setColor(BENCH_COLORS55[i]);
                c.drawText(row.substring(0,sep),padPx,y,pText);
                pText.setColor(0xffeeeeee);
                c.drawText(row.substring(sep+1),padPx+labelWidth55(),y,pText);
                y+=lineH;
            }
        }
        pText.clearShadowLayer();
        c.restore();
    }

'''+s[b:]
p.write_text(s)
edit(p,'            alfRam=String.format(java.util.Locale.US,"RAM %.1f/%.1f GiB",','''            benchRam55=info.totalMem>0?String.format(java.util.Locale.US,"%d MB    %d%%",
                (info.totalMem-info.availMem)/1048576,
                Math.round(100.0*(info.totalMem-info.availMem)/info.totalMem)):"N/A";
            alfRam=String.format(java.util.Locale.US,"RAM %.1f/%.1f GiB",''')
edit(p,'            alfBattery="BAT "+','''            benchBat55=temp!=Integer.MIN_VALUE?String.format(java.util.Locale.US,"%.1f °C",temp/10.0):"N/A";
            alfBattery="BAT "+''')
edit(p,'    void alfLog(String line) {','''    void alfLog(String line) {
        if(line.startsWith("ALF82_FRAME_PACING ")) benchAvg55=field82(line,"fps")+" FPS";
        if(line.startsWith("ALF83_FLIPS ")) benchLow55=field82(line,"low_fps")+" FPS";''')
edit(p,'    void alfReset() {','''    void alfReset() {
        benchAvg55=benchLow55="N/A";''')
# Measure using the same typeface as the drawn text, not the old regular font.
edit(p,'pText.setTypeface(Typeface.MONOSPACE);','pText.setTypeface(Typeface.create(Typeface.MONOSPACE,Typeface.BOLD));')

# Explicit safety policy at startup; native environment is authoritative.
p=home/'Profile82.kt'
edit(p,'toggle("Deferred readback","deferred_readback")','toggle("Deferred readback","deferred_readback"); Text("Stale readback is locked OFF in EXP5.9. Restart to apply.")')

# Last writer of CPU settings must be the user's independent toggles, not
# the legacy adaptive plan which used to re-enable role splitting.
p=pkg/'GameActivity.java'
edit(p,'                Texture51.configure(env, setting("alf51_texture"));','''                env.remove("GOW3_ALF_ROLE_SPLIT");
                env.remove("GOW3_ALF_CPU_BATCH");
                if ("1".equals(setting("alf_role_split"))) env.put("GOW3_ALF_ROLE_SPLIT","1");
                if ("1".equals(setting("alf_cpu_batch"))) env.put("GOW3_ALF_CPU_BATCH","1");
                Texture51.configure(env, setting("alf51_texture"));''')
# Settings line goes to exported game logs, not just Android logcat.
edit(p,'                    out.println("ALF5_REQUEST texture="','''                    out.println("ALF58_CPU requested_roles="+setting("alf_role_split")+
                        " requested_batch="+setting("alf_cpu_batch")+" adaptive="+setting("alf_adaptive"));
                    out.println("ALF5_REQUEST texture="''')
p=home/'Profile82.kt'
edit(p,'            Text("Smooth 30 disables Bloodframe, uses adaptive 8–32 MiB host-copy waves and a 16 MiB retired-image pool. Keep shader cache. Required texture uploads are never dropped.")','''            Text("Smooth 30 disables Bloodframe, uses adaptive 8–32 MiB host-copy waves and a 16 MiB retired-image pool. Keep shader cache. Required texture uploads are never dropped.")
            Button(enabled=enabled,onClick={
                if (!com.gow3.android.data.FrameGenStorage(ctx).setMultiplier(0)) note("Could not disable frame generation; preset not applied")
                else if (!ro.cobrabm.fexdroid.AlfCpuAffinity.select(ctx,255)) note("Could not save CPU selection")
                else apply82(mapOf(
                    "render_resolution" to "360p","alf82_limit" to "60","alf82_dynamic" to "0",
                    "alf82_mode" to "2","frames_queued" to "2","alf82_pacing" to "1",
                    "alf82_smooth" to "1","alf82_low" to "0","alf_adaptive" to "1",
                    "alf_role_split" to "1","alf_cpu_batch" to "1","alf82_upload" to "32",
                    "alf59_helper" to "0","alf59_gpu_profile" to "0","alf59_throughput" to "1",
                    "alf82_pool" to "16","alf82_cache" to "1","alf_prewarm" to "1",
                    "async_shaders" to "0","deferred_readback" to "1","stale_readback" to "0",
                    "alf51_texture" to "4","alf56_wad_full" to "1","load_mods" to "1",
                    "alf_disable_file_mods" to "0","alf4_hero" to "1","alf4_enemy" to "1",
                    "alf4_boss" to "1","alf4_titan" to "1","alf4_world" to "1"))
            }) { Text("Performance 60 FPS • SD870 (FG off)") }
            Text("60 is a target, not guaranteed. GpuComm keeps the permitted fast tier with role balancing enabled. Compare role balancing off if stutter persists.")''')
edit(p,'            toggle("Role balancing","alf_role_split")','''            toggle("Role balancing (keep GpuComm fast tier)","alf_role_split")
            Text("Role balancing OFF is independent of Adaptive GpuComm.")''')

# Keep existing defaults in one place. Fresh installs and FULL GAME ABSOLUTE
# LOW both enable the previously optional command-batching path.
p=home/'Profile82.kt'
edit(p,'"alf_role_split" to "1","alf_cpu_batch" to "0"','"alf_role_split" to "1","alf_cpu_batch" to "1"')
edit(p,'            toggle("Command batching","alf_cpu_batch")','''            toggle("Command batching","alf_cpu_batch")
            toggle("Experimental submission throughput (bounded)","alf59_throughput")
            Text("Keeps up to 6 pending submissions only when pressure is zero and submit latency is low. Turn OFF if device loss recurs.")
            toggle("Parallel texture helper (compatible backend only)","alf59_helper")
            Text("Dense arena / A6xx fallback remains serial for safety. The helper is not a forced multi-thread mode.")
            toggle("GPU timestamp profiling (diagnostic)","alf59_gpu_profile")
            Text("Off removes sampled per-pass timestamps; FPS, waits and upload counters remain.")''')
p=pkg/'GameActivity.java'
edit(p,'                Texture51.configure(env, setting("alf51_texture"));','''                env.put("GOW3_TEXTURE_HELPER","1".equals(setting("alf59_helper"))?"1":"0");
                env.put("GOW3_GPU_PROFILE","1".equals(setting("alf59_gpu_profile"))?"1":"0");
                env.put("ALF59_SUBMIT_THROUGHPUT","1".equals(setting("alf59_throughput"))?"1":"0");
                Texture51.configure(env, setting("alf51_texture"));''')
edit(p,'                    out.println("ALF58_CPU requested_roles="','''                    out.println("ALF59_REQUEST helper="+setting("alf59_helper")+
                        " gpu_profile="+setting("alf59_gpu_profile")+" throughput="+setting("alf59_throughput")+
                        " deferred="+setting("deferred_readback"));
                    out.println("ALF58_CPU requested_roles="''')
