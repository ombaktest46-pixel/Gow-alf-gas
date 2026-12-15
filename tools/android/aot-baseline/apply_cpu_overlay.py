"""Apply the Alf launcher overlay to the exact pinned upstream source."""
from pathlib import Path
import shutil
import sys

overlay = Path(__file__).resolve().parent
upstream = Path(sys.argv[1])
src = upstream / "android-launcher/app/src/main/java"
java = src / "ro/cobrabm/fexdroid"
home = src / "com/gow3/android/feature/home"

def replace(path, before, after):
    s = path.read_text()
    if s.count(before) != 1:
        raise ValueError(f"Expected exactly one source anchor in {path}: {before}")
    path.write_text(s.replace(before, after))

shutil.copy2(overlay / "AlfCpuAffinity.java", java)
shutil.copy2(overlay / "AlfCpuCoreSelector.kt", home)
replace(home / "HomeScreen.kt",
        "        HomeSection(stringResource(R.string.home_section_video)) {",
        "        if (supportsAot) {\n            HomeSection(\"ALF CPU CORE SELECTOR\") {\n                AlfCpuCoreSelector(enabled = !aotBusy && !pkgInstallBusy)\n            }\n        }\n        HomeSection(stringResource(R.string.home_section_video)) {")
replace(java / "Arm64Preparation.java", "        final Process child;",
        "        AlfCpuAffinity.apply(context, builder);\n        final Process child;")
replace(java / "GameActivity.java",
        "        ProcessBuilder b=new ProcessBuilder(args).redirectErrorStream(true);",
        "        ProcessBuilder b=new ProcessBuilder(args).redirectErrorStream(true);\n        if (args.length > 2 && args[0].equals(\"/system/bin/sh\") && args[1].endsWith(\"/run-bionic.sh\") && args[2].equals(\"game\")) AlfCpuAffinity.apply(this, b);")
print("Alf CPU selector overlay applied to both compile and game child processes")

# Set the actual child environment after GameActivity clears it. Auto remains
# unpinned, unless the user explicitly enables the host-role scheduling mode.
replace(java / "GameActivity.java",
        "            GpuDriverManager.configureEnvironment(this,env);",
        """            GpuDriverManager.configureEnvironment(this,env);
            String alfMask=AlfCpuAffinity.hex(AlfCpuAffinity.selected(this));
            if (!alfMask.isEmpty()) env.put("GOW3_ALF_CPU_MASK",alfMask);
            android.util.Log.i("GoW3","ALF_CPU requested="+(alfMask.isEmpty()?"auto":alfMask));""")
