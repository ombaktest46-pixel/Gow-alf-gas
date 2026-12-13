# ARM64 AOT diagnostic baseline

This branch builds a separate launcher using the Daedalus 3.0.0 Bionic
AOT build source (commit ab63209f53442e7e7f025fd09d06198e0c46e102)
and the SHA-256-pinned official v3.0.0 release APK runtime. It does not
use the older Alf FEX CPU, GPU or boot format. Upstream credit and source:
https://github.com/erickmendes22/gow3_android_daedalus_fork/tree/ab63209f53442e7e7f025fd09d06198e0c46e102

Only launcher branding and build setup change. Compiler, cache validation,
native CPU/GPU libraries, payloads and notices are preserved. The build
checks native-only runtime identity, upstream AOT tests, and exact
runtime bytes after signing. The package is com.gow3.android.bionic.ub2,
separate from old Alf Bionic. The diagnostic signing key differs from the
official upstream release; Android will reject an update over that package
if signed differently. Back up game saves before any uninstall.

Test on device: select the user's own game files, use Compile ARM64, and
inspect logs/arm64-compile.log. Success requires the upstream cache
validation marker and a zero exit code. GPU/gameplay testing and Alf
graphics optimizations are deferred until this passes. No game files
are distributed by this workflow.
