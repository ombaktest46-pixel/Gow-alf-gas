# ALF V5.5 CPU/GPU Stability

Base: V5.4 (4019442b038c7f122a7a7b0a3d12c1122f4d6b82). Device log 20261216-094635: ARM64 validated, 5 mounted WAD replacements, 752x424, custom Turnip; device lost on queue submission. Last cumulative MSAA draws 248961, single-sample draws 136622; profile shows guest and backing attachments both at 2x for the major color pass. Do not force the pipeline sample count independently of the attachment and shader semantics. No MSAA fix is claimed.

Native changes:
- Cache checkpoint holds the Vulkan pipeline cache mutex only while reading a snapshot. Hashing and disk writes run outside that lock; a separate save mutex preserves serialized file updates. Partial VK_INCOMPLETE snapshots are skipped. Existing cache identity and file format preserved.
- On a failed queue submission, record the result, tick, queue limit and semaphore counts, then fail fast; do not reuse a failed device or retry blindly. This is diagnosis, not a device-loss recovery mechanism.
- V5.4 recovery and strict presets remain unchanged except their labels. Two one-variable queue A/B actions toggle the existing 4/8 submission limit. No silent change to the driver, resolution, FPS, WAD, thermal policy, AOT, async shader or other settings.
- Same-scene test: keep all settings identical and compare 8 vs 4 submissions, then separately test System versus imported Turnip. 4 may reduce throughput. Do not enable experimental CPU batching during the comparison.
- Build workflow retains V5.4 native tests, signing and direct APK publication. Build and device FPS/stability have not been verified at authoring time.
