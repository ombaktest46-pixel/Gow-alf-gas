# GOW Port Alf V9 - experimental source patch

Base: uploaded Daedalus Fork Android snapshot c09b82fbea4415490b7f19c5053cf7f84d1f9e2f (2.1.6-daedalus.4). This is not the newer 2.1.8 V8 binary. Original license and credits retained. No game assets added.

## Changes
- Application label GOW Port Alf, version 9.0-alf-experimental (Bionic).
- In-game drawer > Graphics settings: Pin threads to selected cores and switches for core 0-7. The mask restricts the launched process and normally its child threads; Android can reject or intersect it. It does not disable physical cores. Default Auto (pin off); F0 selects 4-7; FF selects 0-7. At least one core must remain selected.
- Texture quality: Original (no added bias), Low (+1), Very Low (+2), plus a Very Low toggle on Patches. Renderer adds mip bias only to existing scene G-buffer classification, skipping depth samplers. This is NOT texture allocation downsampling; no guaranteed memory savings or perfect HUD protection.
- Existing validated effect patches exposed in the drawer. The upstream code restricts these and direct resolution patches to supported game executable revisions (notably 01.02); no compatibility bypass.
- Default 540p, 60 FPS engine and cap; stale readback off. Existing installed config may override defaults. No thermal override.
- Upstream driver manifests still pin Turnip 26.3.0-R6 / Gen8; use existing custom driver importer for a compatible Turnip 27.0.0-R2 package. It is NOT bundled in this source.

## Build and test status
Gradle wrapper attempted; network DNS failed (UnknownHostException: services.gradle.org). Android SDK/NDK and git submodule contents missing. No APK built, no Java/Kotlin or native compilation, no phone benchmark. Host ALF tests use a mocked taskset; they do not prove Android affinity or Vulkan behavior. Original launcher contract suite already has 4 failures and 2 errors, unchanged by patch.

## Reproducible next build
Use a real git checkout of the original repository at the above commit, initialize all submodules (`git submodule update --init --recursive`), apply accompanying ALF patch (`git apply GOW-Port-Alf-V9.patch`), then follow `.github/workflows/bionic-apk.yml` (JDK 25, SDK android-37.0, build-tools 36.0.0, NDK 29.0.14206865, Python/Rust/native deps). The workflow builds and signs `out/release/GOW-Port-Alf-V9-arm64.apk`. Workflow branch must be android or experimental-bionic. A fresh signing key may require uninstall of earlier APK; back up save data first. To run host ALF tests: `python -m unittest discover -s tests -p test_alf_v9.py`.

Test core selection in runtime logs (ALF affinity requested/effective), original vs very low mip bias, and Gaia scene before claiming FPS improvements. 40-45 FPS is a target, not benchmark result.
