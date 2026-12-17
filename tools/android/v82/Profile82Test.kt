package com.gow3.android.feature.home

import com.gow3.android.data.Gow3Ini
import java.io.File
import org.junit.Test

class Profile82Test {
    @Test fun independentSettings() {
        val path = File.createTempFile("alf82", ".ini")
        try {
            check(Gow3Ini.write(path, defaults82 + ("vsync" to "1")))
            for ((key, value) in mapOf("alf82_limit" to "43", "frames_queued" to "3")) {
                check(Gow3Ini.write(path, changes82(Gow3Ini.read(path), mapOf(key to value))))
            }
            val saved = Gow3Ini.read(path)
            check(saved["vsync"] == "1" && saved["alf82_limit"] == "43" && saved["frames_queued"] == "3")
            val profile = saved.entries.joinToString("\n", "ALF82\n") { it.key + "=" + it.value }
            check(parse82(profile) == saved)
            check(runCatching { parse82(profile + "\nrandom=1") }.isFailure)
            check(runCatching { parse82(profile.replace("frames_queued=3", "frames_queued=9")) }.isFailure)
        } finally {
            path.delete()
        }
    }
}
