package com.gow3.android.feature.home

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import com.gow3.android.data.Gow3Ini
import com.gow3.android.ui.components.LauncherColors
import java.io.File

@Composable
internal fun AlfPerformanceCard() {
    val context = LocalContext.current
    val config = remember(context) { File(context.filesDir, "gow3port/gow3.ini") }
    var values by remember(config) {
        mutableStateOf(Gow3Ini.read(File(config.parentFile, "gow3.default.ini")) + Gow3Ini.read(config))
    }
    var failed by remember { mutableStateOf(false) }
    fun save(updates: Map<String, String>) {
        failed = !Gow3Ini.write(config, updates)
        if (!failed) values = values + updates
    }
    val mode = values["alf_cpu_mode"] ?: "auto"
    val mask = (values["alf_cpu_mask"]?.toIntOrNull(16) ?: 255).coerceIn(1, 255)
    val pinned = values["alf_pin_cores"] == "1"
    val texture = values["alf_scene_mip"] ?: "0"
    Column(Modifier.fillMaxWidth().padding(vertical = 12.dp)) {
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
