"""Extend the existing Android HUD; all extra samples run on its worker."""
from pathlib import Path
import sys
root=Path(sys.argv[1])/"android-launcher/app/src/main/java/ro/cobrabm/fexdroid"
def replace(path, before, after):
    text=path.read_text()
    if text.count(before)!=1: raise ValueError(f"Missing/ambiguous HUD anchor: {before}")
    path.write_text(text.replace(before,after))
hud=root/"PerfHudOverlay.java"
game=root/"GameActivity.java"
replace(hud,"    private volatile int snapFps = 0;",'''    private volatile int snapFps = 0;
    private volatile String alfRam="RAM N/A", alfBattery="BAT N/A", alfClock="GPU CLK N/A";
    private volatile String alfMods="WAD MODS: pending", alfWad="WAD: N/A";
    private volatile int alfMounted=-1;
    void alfReset() {
        alfMounted=-1; alfMods="WAD MODS: pending"; alfWad="WAD: N/A";
    }
    private static final java.util.regex.Pattern ALF_WAD =
        java.util.regex.Pattern.compile("(?i)([A-Za-z0-9_.-]+\\\\.wad)");
    void alfLog(String line) {
        if (line.startsWith("ALF_WAD_MOUNT count=")) {
            try { alfMounted=Integer.parseInt(line.substring("ALF_WAD_MOUNT count=".length()).trim()); }
            catch (NumberFormatException ignored) {}
        }
        if (line.startsWith("Mods: load_mods=")) {
            alfMods=line.startsWith("Mods: load_mods=0") ? "WAD MODS: OFF" :
                "WAD MODS: ON | mounted "+(alfMounted<0 ? "0" : String.valueOf(alfMounted));
        }
        if (line.contains("WAD_STATS") || line.startsWith("ALF_WAD_TRACE ")) {
            java.util.regex.Matcher m=ALF_WAD.matcher(line);
            if (m.find()) alfWad="LAST WAD: "+m.group(1);
        }
    }
    private void alfSample() {
        android.app.ActivityManager am=(android.app.ActivityManager)context.getSystemService(Context.ACTIVITY_SERVICE);
        if(am!=null) {
            android.app.ActivityManager.MemoryInfo info=new android.app.ActivityManager.MemoryInfo();
            am.getMemoryInfo(info);
            alfRam=String.format(java.util.Locale.US,"RAM %.1f/%.1f GiB",
                (info.totalMem-info.availMem)/1073741824.0,info.totalMem/1073741824.0);
        }
        android.content.Intent battery=context.registerReceiver(null,
            new android.content.IntentFilter(android.content.Intent.ACTION_BATTERY_CHANGED));
        if(battery!=null) {
            int level=battery.getIntExtra("level",-1), scale=battery.getIntExtra("scale",0);
            int temp=battery.getIntExtra("temperature",Integer.MIN_VALUE);
            alfBattery="BAT "+(level>=0 && scale>0 ? (100*level/scale)+"%" : "N/A")+
                (temp!=Integer.MIN_VALUE ? String.format(java.util.Locale.US," | %.1f C battery",temp/10.0) : "");
        }
        String clock=PerfHudMetrics.readFirstLine("/sys/class/kgsl/kgsl-3d0/gpuclk");
        try { alfClock="GPU CLK "+(Long.parseLong(clock)/1000000)+" MHz"; }
        catch(Exception ignored) { alfClock="GPU CLK N/A"; }
    }
    private String[] alfRows() {
        return new String[]{alfRam,alfBattery,alfClock,alfMods,alfWad};
    }''')
replace(hud,"            try { sampleGpu(); } catch (Throwable ignored) {}","            try { sampleGpu(); } catch (Throwable ignored) {}\n            try { alfSample(); } catch (Exception ignored) {}")
replace(hud,"        float width = Math.min(available, Math.max(first, second) + padPx * 2);\n        hudRect.set(0, 0, width, lineH * 2 + padPx * 3);",'''        float widest=Math.max(first,second);
        for(String row:alfRows()) widest=Math.max(widest,pText.measureText(row));
        float width=Math.min(available,widest+padPx*2);
        hudRect.set(0,0,width,lineH*7+padPx*3);''')
replace(hud,"        c.drawText(cpuText(), x, row2, pText);","""        c.drawText(cpuText(), x, row2, pText);
        pText.setColor(0xffeeeeee);
        float y=row2+lineH;
        for(String row:alfRows()) {
            c.drawText(row,padPx,y,pText);
            y+=lineH;
        }""")
replace(game,"            final long launchTime=System.currentTimeMillis();","            final long launchTime=System.currentTimeMillis();\n            if(perfHud!=null) perfHud.alfReset();")
replace(game,"                        out.println(line); out.flush();","                        out.println(line); out.flush();\n                        if(perfHud!=null) perfHud.alfLog(line);")
print("ALF extended HUD applied")
