package com.gow3.android.feature.home

import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import com.gow3.android.data.Gow3Ini
import com.gow3.android.ui.components.LauncherColors
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.io.File
import java.util.zip.ZipInputStream
import java.security.MessageDigest

// The glibc runtime accepts Linux AArch64 KGSL ICD libraries, not Android HALs.
@Composable
internal fun AlfLinuxDriverCard() {
    val context = LocalContext.current
    val config = remember(context) { File(context.filesDir, "gow3port/gow3.ini") }
    val root = remember(context) { File(context.filesDir, "alf-linux-drivers") }
    var values by remember { mutableStateOf(Gow3Ini.read(config)) }
    var installed by remember { mutableStateOf<List<String>>(root.listFiles()?.filter { it.isDirectory && File(it, "libvulkan_freedreno.so").isFile }?.map { it.name }?.sorted() ?: emptyList()) }
    var busy by remember { mutableStateOf(false) }
    var message by remember { mutableStateOf("") }
    val scope = rememberCoroutineScope()
    fun save(key: String, value: String) {
        if (Gow3Ini.write(config, mapOf(key to value))) values = values + (key to value)
        else message = "Could not save settings."
    }
    val picker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) {
            busy = true
            scope.launch {
                try {
                    val id = withContext(Dispatchers.IO) {
                        root.mkdirs()
                        val temporary = File.createTempFile("driver-", ".tmp", root)
                        try {
                            var found = false
                            var entries = 0
                            var total = 0L
                            val stream = context.contentResolver.openInputStream(uri) ?: error("Cannot open ZIP")
                            ZipInputStream(stream).use { zip ->
                                while (true) {
                                    val entry = zip.nextEntry ?: break
                                    require(++entries <= 256) { "Too many ZIP entries" }
                                    val candidate = !entry.isDirectory && entry.name.substringAfterLast('/') == "libvulkan_freedreno.so"
                                    require(!candidate || !found) { "Duplicate driver library" }
                                    val output = if (candidate) temporary.outputStream() else null
                                    try {
                                        val buffer = ByteArray(65536)
                                        while (true) {
                                            val count = zip.read(buffer)
                                            if (count < 0) break
                                            total += count
                                            require(total <= 192L * 1024 * 1024) { "Driver ZIP is too large" }
                                            output?.write(buffer, 0, count)
                                        }
                                    } finally { output?.close() }
                                    if (candidate) found = true
                                    zip.closeEntry()
                                }
                            }
                            require(found) { "ZIP must contain Linux libvulkan_freedreno.so" }
                            val data = temporary.readBytes()
                            require(data.size >= 64 && data[0] == 127.toByte() && data[1] == 69.toByte() &&
                                data[2] == 76.toByte() && data[3] == 70.toByte() && data[4] == 2.toByte() &&
                                data[5] == 1.toByte() && data[16] == 3.toByte() && data[17] == 0.toByte() &&
                                data[18] == 183.toByte() && data[19] == 0.toByte()) { "Expected ARM64 ELF shared library" }
                            val symbols = String(data, Charsets.ISO_8859_1)
                            require(symbols.contains("libc.so.6") && symbols.contains("vk_icdGetInstanceProcAddr")) {
                                "Not a Linux glibc Vulkan ICD. Android AdrenoTools ZIPs need Bionic."
                            }
                            val digest = MessageDigest.getInstance("SHA-256").digest(data).joinToString("") { "%02x".format(it.toInt() and 255) }
                            val dest = File(root, digest)
                            dest.mkdirs()
                            val library = File(dest, "libvulkan_freedreno.so")
                            if (!library.exists()) check(temporary.renameTo(library)) { "Cannot install driver" }
                            digest
                        } finally { temporary.delete() }
                    }
                    installed = (installed + id).distinct().sorted()
                    save("alf_linux_driver", id)
                    message = "Imported. Vulkan compatibility will be checked at game launch."
                } catch (e: Exception) { message = e.message ?: "Import failed" }
                finally { busy = false }
            }
        }
    }
    Column(Modifier.fillMaxWidth().padding(vertical = 12.dp)) {
        Text("CUSTOM TURNIP (LINUX ARM64)", color = LauncherColors.gold)
        Text("Import a trusted glibc/KGSL Turnip ZIP. Android AdrenoTools drivers are not compatible with this runtime.", color = LauncherColors.textMuted)
        val selection = values["alf_linux_driver"] ?: "auto"
        for ((key, title) in listOf("auto" to "Automatic bundled Turnip", "main" to "Bundled main", "gen8" to "Bundled Gen8") + installed.map { it to ("Custom " + it.take(12)) }) {
            Row {
                RadioButton(selected = selection == key, enabled = !busy, onClick = { save("alf_linux_driver", key) })
                Text(title, color = LauncherColors.textPrimary, modifier = Modifier.padding(top = 12.dp))
            }
        }
        TextButton(enabled = !busy, onClick = { picker.launch(arrayOf("application/zip", "application/octet-stream", "application/x-zip-compressed")) }) {
            Text(if (busy) "Importing..." else "Import custom driver ZIP")
        }
        Text("ARM64 SHADER COMPILER", color = LauncherColors.gold)
        Text("Native shader workers (restart required)", color = LauncherColors.textMuted)
        Row {
            for (n in listOf("1", "2", "3", "4")) {
                TextButton(onClick = { save("alf_shader_workers", n) }) {
                    Text(if ((values["alf_shader_workers"] ?: "2") == n) "✓ " + n else n)
                }
            }
        }
        Row {
            Text("Async shader compilation", color = LauncherColors.textPrimary, modifier = Modifier.weight(1f))
            Switch(checked = values["async_shaders"] != "0", onCheckedChange = { save("async_shaders", if (it) "1" else "0") })
        }
        Row {
            Text("Persistent driver shader cache", color = LauncherColors.textPrimary, modifier = Modifier.weight(1f))
            Switch(checked = values["alf_driver_cache"] != "0", onCheckedChange = { save("alf_driver_cache", if (it) "1" else "0") })
        }
        if (message.isNotEmpty()) Text(message, color = LauncherColors.gold)
    }
}
