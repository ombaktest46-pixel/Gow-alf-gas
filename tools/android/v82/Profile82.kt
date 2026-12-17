package com.gow3.android.feature.home

import android.content.ClipData
import android.content.ClipboardManager
import android.widget.Toast
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import java.io.File

private val off82 = listOf("disable_dynamic_shadows","patch_disable_ssao","patch_disable_motion_blur",
    "patch_disable_dof","patch_disable_bloom","patch_disable_soft_particles")
private fun preset82(i:Int) = mapOf(
    "render_resolution" to listOf("360p","540p","540p","720p","900p","native")[i],
    "alf_very_low_texture" to listOf("2","1","0","0","0","0")[i],
    "patch_msaa_1x" to if(i<3) "1" else "0",
    "anisotropy" to listOf("0","0","2","4","8","0")[i],
    "alf_extreme_fx" to if(i==0) "1" else "0"
) + off82.mapIndexed { n,k -> k to if(i<3 || (i==3 && n in 2..3)) "1" else "0" }.toMap()

internal val defaults82 = preset82(1) + mapOf(
    "fps_limit" to "60","engine_fps" to "60","alf_pace45" to "0","alf82_limit" to "60",
    "frames_queued" to "2","alf82_mode" to "1","alf82_min" to "35","alf82_max" to "60",
    "alf82_dynamic" to "0","alf82_smooth" to "1","alf82_pacing" to "1","alf82_low" to "0",
    "alf82_upload" to "0","alf82_pool" to "24","alf82_relief" to "0","alf_adaptive" to "1",
    "alf_role_split" to "1","alf_cpu_batch" to "0","alf_prewarm" to "1","async_shaders" to "0",
    "deferred_readback" to "1","stale_readback" to "0","alf82_workers" to "0","alf82_copy" to "0",
    "alf81_trace" to "0","vsync" to "0","alf_one_shader_worker" to "0","alf82_cache" to "1")
private val choices82 = mapOf(
    "render_resolution" to "240p 360p 424p 480p 540p 720p 900p native",
    "frames_queued" to "1 2 3 4 0","alf82_mode" to "0 1 2 3","alf82_pool" to "0 8 16 24 32 64",
    "alf82_upload" to "0 8 16 32 64","alf82_workers" to "0 1 2 3 4","alf82_copy" to "0 1 2 3 4",
    "alf_very_low_texture" to "0 1 2","anisotropy" to "0 2 4 8 16",
    "fps_limit" to "60","engine_fps" to "60","alf_pace45" to "0")
internal fun parse82(input:String):Map<String,String> {
    require(input.length<4096 && input.startsWith("ALF82\n"))
    val map=input.trim().lines().drop(1).associate { it.substringBefore('=') to it.substringAfter('=') }
    require(map.keys==defaults82.keys)
    for ((k,v) in map) require(when(k){
        "alf82_limit","alf82_min","alf82_max" -> (v.toIntOrNull() ?: -1) in 20..60 || (k=="alf82_limit" && v=="0")
        else -> v in (choices82[k] ?: "0 1").split(" ")
    })
    require(map.getValue("alf82_min").toInt()<=map.getValue("alf82_max").toInt())
    return map
}

internal fun changes82(current:Map<String,String>, edits:Map<String,String>):Map<String,String> {
    if ("alf82_limit" !in edits) return edits
    // FpsSelection derives VSync from the guest clock. Keep presentation independent.
    return mapOf("vsync" to (current["vsync"] ?: "0")) + edits +
        mapOf("fps_limit" to "60","engine_fps" to "60","alf_pace45" to "0")
}

@Composable
internal fun Profile82(ini:Map<String,String>, enabled:Boolean, save:(Map<String,String>)->Unit) {
    val ctx=LocalContext.current
    val values=defaults82+ini
    var section by remember { mutableStateOf("General") }
    var clear by remember { mutableStateOf("") }
    val tabs=listOf("General","FPS & pacing","Rendering","Textures","Effects","Performance","CPU","GPU","Experimental","HUD")
    fun note(s:String)=Toast.makeText(ctx,s,Toast.LENGTH_SHORT).show()
    fun apply82(m:Map<String,String>)=save(changes82(values,m))
    @Composable fun buttons(labels:List<String>, selected:Int=-1, action:(Int)->Unit) {
        Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),horizontalArrangement=Arrangement.spacedBy(6.dp)) {
            labels.forEachIndexed { i,s -> OutlinedButton(enabled=enabled,onClick={action(i)}) { Text(if(i==selected) "✓ "+s else s) } }
        }
    }
    @Composable fun pick(label:String,k:String,raw:String=choices82[k] ?: "0 1",names:String="") {
        val options=raw.split(" ")
        Text(label)
        buttons(if(names.isEmpty()) options else names.split("|"),options.indexOf(values[k])) { idx ->
            val v=options[idx]
            if(k=="alf82_min" && v.toInt()>values.getValue("alf82_max").toInt() ||
               k=="alf82_max" && v.toInt()<values.getValue("alf82_min").toInt()) note("Check dynamic FPS bounds")
            else apply82(mapOf(k to v))
        }
    }
    @Composable fun toggle(label:String,key:String)=pick(label,key,names="Off|On")
    Text("Changes apply on the next game launch. Swipe for more options.")
    buttons(tabs,tabs.indexOf(section)){section=tabs[it]}
    when(section){
        "General" -> {
            Text("ALF SD870 Gameplay Performance • 540p / 60 • 2 frames")
            buttons(listOf("Reset to defaults","Extreme Gameplay")) {
                ro.cobrabm.fexdroid.AlfCpuAffinity.select(ctx,0)
                apply82(if(it==0) defaults82 else defaults82+preset82(0))
            }
            Text("Graphics presets • edit individual settings for a custom profile")
            buttons(listOf("Extreme Low","Very Low","Low","Medium","High","Original")){apply82(preset82(it))}
            buttons(listOf("Copy profile","Import from clipboard")) {
                val cb=ctx.getSystemService(ClipboardManager::class.java)
                    ?: return@buttons note("Clipboard unavailable")
                runCatching {
                    if(it==0){
                        val data=defaults82.keys.joinToString("\n","ALF82\n"){k-> k+"="+values[k]}
                        parse82(data)
                        cb.setPrimaryClip(ClipData.newPlainText("ALF82",data))
                        note("Profile copied")
                    } else apply82(parse82(cb.primaryClip?.getItemAt(0)?.text.toString()))
                }.onFailure{note("Unsupported profile values")}
            }
        }
        "FPS & pacing" -> {
            pick("FPS limit","alf82_limit","20 25 30 35 40 45 50 55 60 0","20|25|30|35|40|45|50|55|60|Off")
            var custom by remember { mutableStateOf("") }
            OutlinedTextField(value=custom,onValueChange={custom=it.take(2)},label={Text("Custom FPS 20–60")})
            buttons(listOf("Apply custom limit")) {
                val n=custom.toIntOrNull() ?: 0
                if(n in 20..60) apply82(mapOf("alf82_limit" to n.toString())) else note("Choose 20–60 FPS")
            }
            Text("Off removes the extra limiter. Guest timing stays at 60 Hz. 90 and 120 FPS unavailable.")
            toggle("Frame pacing","alf82_pacing")
            toggle("Smooth deadlines","alf82_smooth")
            toggle("Dynamic FPS within limit","alf82_dynamic")
            pick("Minimum","alf82_min","20 25 30 35 40 45 50 55")
            pick("Maximum","alf82_max","30 35 40 45 50 55 60")
            pick("Android presentation","vsync",names="Auto|FIFO / VSync")
        }
        "Rendering" -> {
            pick("Resolution • native is 1080p","render_resolution")
            pick("MSAA • required 2x passes can remain","patch_msaa_1x",names="Original|Request 1x")
            Text("Custom dimensions, dynamic scale, forced samples and draw distance lack validated game patches.")
        }
        "Textures" -> {
            pick("Scene textures","alf_very_low_texture",names="Original|Very Low|Extreme Low")
            pick("Anisotropy • 0 uses game choice","anisotropy")
            pick("Retired image pool MiB • 0 disables reuse","alf82_pool")
            pick("Upload wave MiB • 0 auto","alf82_upload")
            toggle("Texture memory relief","alf82_relief")
        }
        "Effects" -> {
            off82.forEachIndexed { i,k -> toggle("Disable "+listOf("dynamic shadows","SSAO","motion blur","depth of field","bloom","soft particles")[i],k) }
            toggle("Reduce verified weapon smoke with WAD mods","alf_extreme_fx")
            Text("Other scene, skill and geometry overrides are unavailable.")
        }
        "Performance" -> {
            pick("Frames queued","frames_queued",names="1 Minimum|2 Balanced|3 Throughput|4 Experimental|Auto")
            Text("Four requires four available frame slots. Low latency caps the queue at one.")
            toggle("Low latency","alf82_low")
            pick("FPS stabilizer","alf82_mode",names="Off|Balanced|Performance|Aggressive")
        }
        "CPU" -> {
            toggle("Adaptive GpuComm","alf_adaptive")
            toggle("Role balancing","alf_role_split")
            toggle("Command batching","alf_cpu_batch")
            pick("Shader workers • 0 auto","alf82_workers")
            pick("Copy workers • 0 auto","alf82_copy")
            Text("Individual core selection is below.")
        }
        "GPU" -> {
            toggle("Pipeline cache","alf82_cache")
            toggle("Prewarm combat shaders first","alf_prewarm")
            buttons(listOf("Clear shader cache","Clear ARM64 AOT cache")) {clear=if(it==0)"gow3port/user/cache" else "gow3-aot"}
            Text("Select an installed Turnip driver in GPU drivers.")
        }
        "Experimental" -> {toggle("Async shaders","async_shaders");toggle("Deferred readback","deferred_readback")}
        "HUD" -> toggle("Queue, frame times and memory diagnostics","alf81_trace")
    }
    if(clear.isNotEmpty()) AlertDialog(onDismissRequest={clear=""},title={Text("Clear "+clear+"?")},
        text={Text("Close the game first. Clearing AOT requires compilation on the next launch.")},
        confirmButton={TextButton(enabled=enabled,onClick={
            val dir=File(ctx.filesDir,clear)
            val ok=dir.canonicalFile==dir.absoluteFile && (!dir.exists() || dir.deleteRecursively())
            note(if(ok)"Cache cleared" else "Could not clear cache")
            clear=""
        }){Text("Clear")}},dismissButton={TextButton(onClick={clear=""}){Text("Cancel")}})
}
