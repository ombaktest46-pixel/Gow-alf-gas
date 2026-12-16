package com.gow3.android.feature.home

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.compose.foundation.selection.selectable
import androidx.compose.ui.semantics.Role
import com.gow3.android.ui.components.LauncherColors

private val stableProfile = mapOf(
    "render_resolution" to "540p",
    "engine_fps" to "60",
    "frames_queued" to "2",
    "alf_cpu_mode" to "auto",
    "alf_pin_cores" to "0",
    "alf_scene_mip" to "2",
    "async_shaders" to "0"
)
private val linuxProfile = stableProfile + mapOf(
    "alf_shader_workers" to "2",
    "alf_driver_cache" to "1"
)

@Composable
internal fun AlfPerformanceCard(
    values: Map<String, String>,
    isBionic: Boolean,
    save: (Map<String, String>) -> Unit
) {
    val profile = if (isBionic) stableProfile else linuxProfile
    val mode = values["alf_cpu_mode"] ?: "auto"
    val mask = (values["alf_cpu_mask"]?.toIntOrNull(16) ?: 255).coerceIn(1, 255)
    val pinned = values["alf_pin_cores"] == "1"
    val texture = values["alf_scene_mip"] ?: "2"
    Column(Modifier.fillMaxWidth().padding(vertical = 12.dp)) {
        Card(
            modifier = Modifier.fillMaxWidth(),
            colors = CardDefaults.cardColors(containerColor = LauncherColors.surface)
        ) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("Snapdragon 870  ·  Adreno 650", color = LauncherColors.gold)
                Text("540p  ·  Very Low textures", style = MaterialTheme.typography.titleLarge,
                    color = LauncherColors.textPrimary)
                Text("60 Hz engine, 2 frames in flight, automatic CPU scheduling, async shaders off. Applies on next launch.",
                    color = LauncherColors.textMuted)
                if (!isBionic) Text("2 shader workers and persistent driver cache.",
                    color = LauncherColors.textMuted)
                for (fps in listOf("30", "45", "60")) {
                    val preset = profile + ("fps_limit" to fps)
                    val active = preset.all { (key, value) -> values[key] == value }
                    Button(onClick = { save(preset) }, enabled = !active,
                        modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp)) {
                        Text(if (active) "$fps FPS selected" else "Apply $fps FPS")
                    }
                }
            }
        }
        Spacer(Modifier.height(16.dp))
        Text("CPU scheduling", color = LauncherColors.gold)
        val modes = listOf("auto" to "Auto", "all" to "All", "big" to "Big", "custom" to "Custom")
        BoxWithConstraints(Modifier.fillMaxWidth()) {
            val columns = if (maxWidth >= 420.dp) 4 else 2
            Column {
                for (group in modes.chunked(columns)) {
                    Row(Modifier.fillMaxWidth()) {
                        for ((key, label) in group) {
                            val selected = if (pinned) mode == key else key == "auto"
                            TextButton(modifier = Modifier.weight(1f), onClick = {
                                save(mapOf("alf_cpu_mode" to key, "alf_pin_cores" to if (key == "auto") "0" else "1"))
                            }) { Text(if (selected) "✓ " + label else label) }
                        }
                    }
                }
            }
        }
        if (pinned && mode == "custom") for (group in 0..1) {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceEvenly) {
                for (core in group * 4 until group * 4 + 4) {
                    val bit = 1 shl core
                    val checked = mask and bit != 0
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
            if (isBionic && key == "3") continue
            Row(Modifier.fillMaxWidth().heightIn(min = 48.dp).selectable(
                selected = texture == key, role = Role.RadioButton,
                onClick = { save(mapOf("alf_scene_mip" to key)) }
            ), verticalAlignment = Alignment.CenterVertically) {
                RadioButton(selected = texture == key, onClick = null)
                Spacer(Modifier.width(12.dp))
                Text(label, color = LauncherColors.textPrimary)
            }
        }
        Text("Scene-only mip bias; UI and depth passes excluded. Does not reduce allocated texture memory.", color = LauncherColors.textMuted)
    }
}
