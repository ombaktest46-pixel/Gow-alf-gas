package com.gow3.android.feature.home

import android.widget.Toast
import androidx.compose.foundation.layout.*
import androidx.compose.material3.Checkbox
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import com.gow3.android.ui.components.LauncherColors
import ro.cobrabm.fexdroid.AlfCpuAffinity

@Composable
internal fun AlfCpuCoreSelector(enabled: Boolean) {
    val context = LocalContext.current
    var mask by remember { mutableIntStateOf(AlfCpuAffinity.selected(context)) }
    DisposableEffect(context) {
        val prefs = context.getSharedPreferences("alf_performance", android.content.Context.MODE_PRIVATE)
        val listener = android.content.SharedPreferences.OnSharedPreferenceChangeListener { _, key ->
            if (key == "cpu_mask") mask = AlfCpuAffinity.selected(context)
        }
        prefs.registerOnSharedPreferenceChangeListener(listener)
        onDispose { prefs.unregisterOnSharedPreferenceChangeListener(listener) }
    }
    fun save(next: Int) {
        if (AlfCpuAffinity.select(context, next)) mask = next
        else Toast.makeText(context, "Could not save CPU core selection", Toast.LENGTH_SHORT).show()
    }
    Text("CPU affinity: " + when(mask) {
        0 -> "Auto"
        240 -> "Performance (4–7)"
        255 -> "All (0–7)"
        else -> "Custom"
    }, color = LauncherColors.textPrimary)
    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceEvenly) {
        TextButton(enabled = enabled, onClick = { save(0) }) { Text(if (mask == 0) "✓ Auto" else "Auto") }
        TextButton(enabled = enabled, onClick = { save(240) }) { Text(if (mask == 240) "✓ Performance" else "Performance") }
        TextButton(enabled = enabled, onClick = { save(255) }) { Text(if (mask == 255) "✓ All" else "All") }
    }
    for (group in 0..1) {
        Text(if (group == 0) "Efficiency cores" else "Performance cores (core 7: prime)", color = LauncherColors.textMuted)
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceEvenly) {
            for (core in group*4 until group*4+4) {
                val bit = 1 shl core
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    Text("Core $core", color = LauncherColors.textPrimary)
                    Checkbox(checked = mask != 0 && mask and bit != 0, enabled = enabled,
                        onCheckedChange = { checked ->
                            val next = if (checked) mask or bit else mask and bit.inv()
                            save(next)
                        })
                }
            }
        }
    }
    Text("Poco F4 / Snapdragon 870 layout. Select individual cores for a custom mask. Applies to the next ARM64 compile and game launch. Android may restrict affinity.", color = LauncherColors.textMuted)
}
