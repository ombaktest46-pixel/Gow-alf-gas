# ALF V5.7 — shader cache and Vulkan stability

Base: V5.6 a38b2fe57bd6e9f4c7d0d42674b18d46bf5addb1. Device log 20261216-132054: CUSA01715-ubo2/profile.bin absent at startup, driver pipeline cache saved up to 17,016,781 bytes, queue submission failed with VK_ERROR_DEVICE_LOST at tick 38122 (limit 8). The missing profile does not establish why it was absent; the cache path, installation and prior abrupt shutdown are possible factors.

Native changes:
- Store the small non-archived shader compatibility profile synchronously using a same-directory temporary file and rename; report commit or failure. Other cached blobs remain asynchronous. Existing archive behavior, profile compatibility checking, directory naming and driver cache identity stay unchanged. This does not guarantee survival of a device power loss or recover a missing prior cache.
- Reject non-archived blob reads that cannot open, are misaligned, or return a short read rather than silently accepting incomplete data.
- When submission fails, log the cached completed GPU timeline tick and the distance to the failed submission, without querying or reusing a lost Vulkan device. This is diagnostic, not recovery.
- No new default changes to CPU affinity, GC filter, submission limit, async, graphics, WAD or AOT. No forced MSAA override.

A/B: keep Turnip, 424p, 60 FPS, submission 8, async OFF, and the existing shader cache. First test Fast readback OFF with Smart GPU readback ON. Close normally and repeat the same scene; confirm ALF_V57_PROFILE and pipeline warm-up/driver cache logs. If device lost recurs, collect the new timeline line. Compile and device results not verified at authoring time.
