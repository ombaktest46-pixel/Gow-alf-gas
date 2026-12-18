# Applied only to the separate graphics lab. The stability build has no lab code.
p=home/'Profile82.kt'
edit(p,'internal val defaults82 = preset82(1) + mapOf(','''private val labDefaults = mapOf(
    "alf4_mip" to "0", "alf4_boss" to "0", "alf4_titan" to "0", "alf4_world" to "0",
    "alf_combat_fx" to "0", "alf_ambient_fx" to "0")
internal val defaults82 = preset82(1) + labDefaults + mapOf(''')
edit(p,'val map=mapOf("alf83_resolution"', 'val map=labDefaults+mapOf("alf83_resolution"')
edit(home/'HomeScreen.kt','V8.2   /   NATIVE ENGINE','EXP4.1   /   NATIVE ENGINE')
edit(p,'val tabs=listOf("General",','val tabs=listOf("Ultra Potato","General",')
edit(p,'        "Effects" -> {','''        "Ultra Potato" -> {
            Text("Ultra Potato Optimization • test one change at a time")
            Text("Experimental. Restart game after each change. Off restores the previous scene texture setting.")
            toggle("Ultra Low Texture • opaque scene mip 3–6","alf4_mip")
            Text("WAD overlays require Load WAD Mods. Only matching archive hashes are accepted.")
            toggle("Boss Texture Reduction • Poseidon","alf4_boss")
            toggle("Titan textures • OlyTitan1 and TitanFight","alf4_titan")
            toggle("Environment Simplification • selected surfaces only","alf4_world")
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
            Text("For verified shadow, bloom, blur and SSAO patches, see Effects.")
        }
        "Effects" -> {''')
p=pkg/'GameActivity.java'
edit(p,'                String level=setting("alf_very_low_texture");','''                if ("1".equals(setting("alf4_mip"))) env.put("ALF4_MIP","1");
                for (String group : new String[]{"BOSS","TITAN","WORLD"}) {
                    if (mods && "1".equals(setting("alf4_"+group.toLowerCase(java.util.Locale.ROOT))))
                        env.put("ALF4_"+group,"1");
                }
                String level=setting("alf_very_low_texture");''')
p=pkg/'PerfHudOverlay.java'
edit(p,'    void alfReset() {','''    private volatile String labMip="Mip overrides N/A", labWad="Overlay pending";
    private int labBuilt=0;
    void alfReset() {
        labBuilt=0; labMip="Mip overrides N/A"; labWad="Overlay pending";''')
edit(p,'    void alfLog(String line) {','''    void alfLog(String line) {
        if (line.startsWith("ALF_EXP4_MIP ")) labMip="Ultra binds "+field82(line,"bound")+" mip5/6 "+field82(line,"mip56");
        if (line.startsWith("ALF_EXP4_WAD verified=")) ++labBuilt;
        if (line.startsWith("ALF_WAD_MOUNT count=")) labWad="Verified "+labBuilt+" / all WAD mounts "+field82(line,"count");''')
edit(p,'new String[13]','new String[14]')
edit(p,'        return alfDisplay;','''        alfDisplay[13]=labMip+" • "+labWad;
        return alfDisplay;''')
edit(p,'lineH*15','lineH*16')
p=root/'android-launcher/app/src/test/java/com/gow3/android/feature/home/Profile82Test.kt'
edit(p,'    @Test fun independentSettings()', '''    @Test fun labDefaultsOffAndMigrated() {
        val keys = listOf("alf4_mip","alf4_titan","alf4_world","alf4_boss")
        val legacy = defaults82.filterKeys { it !in keys }.entries.joinToString("\\n","ALF82\\n") { it.key+"="+it.value }
        check(keys.all { defaults82[it]=="0" && parse82(legacy)[it]=="0" })
        for (k in keys) {
            val changed = defaults82 + (k to "1")
            check(parse82(changed.entries.joinToString("\\n","ALF82\\n") {it.key+"="+it.value})==changed)
        }
    }
    @Test fun independentSettings()''')
