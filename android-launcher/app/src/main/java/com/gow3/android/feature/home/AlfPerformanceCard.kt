package com.gow3.android.feature.home

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.gow3.android.ui.components.LauncherColors

@Composable
internal fun AlfPerformanceCard(values: Map<String, String>, saveAll: (Map<String, String>) -> Boolean, isBionic: Boolean) {
    var failed by remember { mutableStateOf(false) }
    fun save(updates: Map<String, String>) { failed = !saveAll(updates) }
    val mode = values["alf_cpu_mode"] ?: "auto"
    val mask = (values["alf_cpu_mask"]?.toIntOrNull(16) ?: 255).coerceIn(1, 255)
    val pinned = values["alf_pin_cores"] == "1"
    val texture = values["alf_scene_mip"] ?: "0"
    Column(Modifier.fillMaxWidth().padding(vertical = 12.dp)) {
        if (isBionic) {
            Text("ALF BIONIC • PERFORMANCE PRESETS", color = LauncherColors.gold)
            Text("Presets change graphics settings only. Your selected driver and CPU cores are preserved.", color = LauncherColors.textMuted)
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceEvenly) {
                for ((name, resolution, fps, mip) in listOf(
                    listOf("Stable", "540p", "30", "0"),
                    listOf("Balanced", "540p", "60", "1"),
                    listOf("Performance", "360p", "60", "2")
                )) {
                    TextButton(onClick = {
                        save(mapOf(
                            "render_resolution" to resolution, "fps_limit" to fps, "engine_fps" to "60",
                            "alf_scene_mip" to mip, "frames_queued" to "2", "anisotropy" to "0",
                            "async_shaders" to "1", "alf_shader_workers" to "2", "alf_driver_cache" to "1",
                            "deferred_readback" to "1", "stale_readback" to "0",
                            "patch_disable_ssao" to "1", "patch_disable_motion_blur" to "1",
                            "patch_disable_dof" to "1", "patch_disable_soft_particles" to "1",
                            "patch_disable_bloom" to if (name == "Performance") "1" else "0"
                        ))
                    }) { Text(name) }
                }
            }
            Text("Resolution and effect patches require a supported game executable. FPS is a target, not a guarantee.", color = LauncherColors.textMuted)
            Spacer(Modifier.height(12.dp))
            Text("GRAPHICS EFFECTS", color = LauncherColors.gold)
            for ((key, label, defaultOn) in listOf(
                Triple("patch_disable_ssao", "Disable SSAO", true),
                Triple("patch_disable_motion_blur", "Disable motion blur", true),
                Triple("patch_disable_dof", "Disable depth of field", true),
                Triple("patch_disable_bloom", "Disable bloom", false),
                Triple("patch_disable_soft_particles", "Disable soft particles", true),
                Triple("disable_dynamic_shadows", "Disable dynamic shadows (verified builds only)", false),
                Triple("deferred_readback", "Deferred readback", true),
                Triple("stale_readback", "Stale readback (experimental)", false),
                Triple("expand_video_arena", "Expand video arena (more memory)", true)
            )) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(label, Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = values[key]?.let { it == "1" } ?: defaultOn,
                        onCheckedChange = { save(mapOf(key to if (it) "1" else "0")) })
                }
            }
            Spacer(Modifier.height(12.dp))
        }
        Text("ALF V9 • CPU CORE SELECTOR", color = LauncherColors.gold)
        Text("Changes apply on next launch. Auto uses Android scheduling.", color = LauncherColors.textMuted)
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text("Pin Threads to Cores", Modifier.weight(1f), color = LauncherColors.textPrimary)
            Switch(checked = pinned, onCheckedChange = {
                save(mapOf("alf_pin_cores" to if (it) "1" else "0",
                    "alf_cpu_mode" to if (it && mode == "auto") "custom" else mode))
            })
        }
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceEvenly) {
            for ((key, label) in listOf("auto" to "Auto", "all" to "All", "big" to "Big", "custom" to "Custom")) {
                TextButton(onClick = {
                    save(mapOf("alf_cpu_mode" to key, "alf_pin_cores" to if (key == "auto") "0" else "1") +
                        when (key) { "all" -> mapOf("alf_cpu_mask" to "ff"); "big" -> mapOf("alf_cpu_mask" to "f0"); else -> emptyMap() })
                }) { Text(if (mode == key) "✓ " + label else label) }
            }
        }
        for (group in 0..1) {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceEvenly) {
                for (core in group * 4 until group * 4 + 4) {
                    val bit = 1 shl core
                    val checked = when (mode) { "all" -> true; "big" -> core >= 4; else -> mask and bit != 0 }
                    Column(horizontalAlignment = Alignment.CenterHorizontally) {
                        Text("Core " + core, color = LauncherColors.textPrimary)
                        Checkbox(checked = checked, enabled = pinned && mode == "custom",
                            onCheckedChange = { selected ->
                                val updated = if (selected) mask or bit else mask and bit.inv()
                                if (updated != 0) save(mapOf("alf_cpu_mask" to updated.toString(16)))
                            })
                    }
                }
            }
        }
        Text("Big: cores 4–7 on Snapdragon 870. Android may restrict available cores.", color = LauncherColors.textMuted)
        Spacer(Modifier.height(12.dp))
        Text("SCENE TEXTURE QUALITY", color = LauncherColors.gold)
        for ((key, label) in listOf("0" to "Original", "1" to "Low", "2" to "Very Low", "3" to "Extreme Low (experimental)")) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                RadioButton(selected = texture == key, onClick = { save(mapOf("alf_scene_mip" to key)) })
                Text(label, color = LauncherColors.textPrimary)
            }
        }
        Text("Scene-only mip bias; UI and depth passes excluded. Does not reduce allocated texture memory.", color = LauncherColors.textMuted)
        if (failed) Text("Could not save settings.", color = LauncherColors.gold)
    }
}
