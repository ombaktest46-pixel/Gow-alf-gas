"""Apply after the V8 renderer overlays. Refuse drift in the pinned sources."""
from pathlib import Path
import shutil
import sys

base = Path(sys.argv[1]) / 'gpu/shadps4/video_core'
vk = base / 'renderer_vulkan'
tc = base / 'texture_cache'
for header in ('policy81.h','alf81.h'):
    shutil.copyfile(Path(__file__).with_name(header), vk/header)

def edit(path, old, new, count=1):
    src = path.read_text()
    if src.count(old) != count:
        raise ValueError(f'{path}: expected {count} anchors for {old!r}, got {src.count(old)}')
    path.write_text(src.replace(old,new))

def include(path):
    path.write_text('#include "video_core/renderer_vulkan/alf81.h"\n'+path.read_text())

scheduler = vk/'vk_scheduler.cpp'
sem = vk/'vk_semaphore.cpp'
resources = vk/'vk_resource_pool.cpp'
frame = vk/'frame.h'
profiler = vk/'vk_gpu_profiler.cpp'
runtime = vk/'vk_runtime.cpp'
image = tc/'image.cpp'
ih = tc/'image.h'
cache = tc/'texture_cache.cpp'
ch = tc/'texture_cache.h'
buffer = base/'buffer_cache/buffer_cache.cpp'
for path in (scheduler,sem,resources,frame,profiler,runtime,image,cache,buffer):
    include(path)

# The original search closure kept the stale counter even after Refresh().
edit(resources,'[this, gpu_tick]', '[this, &gpu_tick]')
edit(resources,'    // The pool has run out.', '''    if (result != vk::Result::eErrorOutOfPoolMemory &&
        result != vk::Result::eErrorFragmentedPool)
        alf81::stop("descriptor-allocate",int(result),work_semaphore->CurrentTick());
    // The pool has run out.''')
edit(resources,'        ASSERT_MSG(reset_result == vk::Result::eSuccess,',
'''        if (reset_result != vk::Result::eSuccess)
            alf81::stop("descriptor-reset",int(reset_result),tick,work_semaphore->KnownGpuTick());
        ASSERT_MSG(reset_result == vk::Result::eSuccess,''')
edit(resources,'    result = device.allocateDescriptorSets(&alloc_info, desc_sets.data());',
'''    result = device.allocateDescriptorSets(&alloc_info, desc_sets.data());
    if (result != vk::Result::eSuccess)
        alf81::stop("descriptor-retry",int(result),work_semaphore->CurrentTick());''')
edit(resources,'    ASSERT_MSG(pool_result == vk::Result::eSuccess, "Failed to create descriptor pool: {}",',
'''    if (pool_result != vk::Result::eSuccess)
        alf81::stop("descriptor-create",int(pool_result),work_semaphore->CurrentTick());
    ASSERT_MSG(pool_result == vk::Result::eSuccess, "Failed to create descriptor pool: {}",''')
edit(sem,'    auto [result, counter] =', '    alf81::guard();\n    auto [result, counter] =')
edit(sem,'        std::abort(); // never publish an unverified timeline value',
     '        alf81::stop("timeline-query",int(result),CurrentTick(),KnownGpuTick());')
edit(sem,'    auto known = KnownGpuTick();','    alf81::publish(alf81::completed,counter);\n    auto known = KnownGpuTick();')
edit(sem,'    vk::Result result;','    const auto start81 = alf81::enabled() ? alf81::us() : 0;\n    vk::Result result;')
edit(sem,'        result = instance.GetDevice().waitSemaphores', '        alf81::guard();\n        result = instance.GetDevice().waitSemaphores')
edit(sem,'        std::abort();','        alf81::stop("timeline-wait",int(result),tick,KnownGpuTick());')
edit(sem,'    // Completion of this tick', '''    if (start81) {
        alf81::add(alf81::waits);
        alf81::add(alf81::waitUs,alf81::us()-start81);
    }
    alf81::publish(alf81::completed,tick);
    // Completion of this tick''')

# Preserve the manual cap and all mandatory readback waits.
edit(scheduler,'    static const u64 MaxAndroidInFlightSubmissions = [] {',
     '    static const u64 cap81 = [] {')
edit(scheduler,'    if (bounded_submit && signal_value > MaxAndroidInFlightSubmissions) {',
'''    static thread_local alf81::Depth controller81;
    static thread_local alf81::U latency81 = 0;
    const u64 MaxAndroidInFlightSubmissions = std::min<u64>(cap81,controller81.update(
        alf81::pressure.load(),alf81::frameUs.load(),alf81::targetUs.load(),latency81));
    alf81::depth.store(bounded_submit ? MaxAndroidInFlightSubmissions : 0);
    if (bounded_submit && signal_value > MaxAndroidInFlightSubmissions) {''')
edit(scheduler,'    const u64 signal_value = work_semaphore.NextTick();',
     '    alf81::guard();\n    const u64 signal_value = work_semaphore.NextTick();')
edit(scheduler,'    auto submit_result = instance.GetGraphicsQueue().submit(submit_info, info.fence);',
'''    alf81::guard();
    const auto t81 = alf81::us();
    auto submit_result = instance.GetGraphicsQueue().submit(submit_info, info.fence);
    const auto elapsed81 = alf81::us()-t81;
    latency81 = std::max(elapsed81,latency81*7/8);
    alf81::publish(alf81::peakSubmit,elapsed81);
    alf81::add(alf81::submits);
    alf81::add(alf81::submitUs,elapsed81);
    if (submit_result == vk::Result::eSuccess) alf81::submitted.store(signal_value);''')
edit(scheduler,'        std::abort(); // no reuse of failed submissions',
     '        alf81::stop("queue-submit",int(submit_result),signal_value,work_semaphore.KnownGpuTick());')
edit(frame,'    if (first) return;', '''    if (first) return;
    alf81::frameUs.store(std::clamp<int64_t>(gap,0,1000000));
    alf81::targetUs.store(1000000/target());''')
edit(frame,'    batch.store(limit,std::memory_order_relaxed);',
'''    if (alf81::pressure.load()>=2) limit=4;
    batch.store(limit,std::memory_order_relaxed);''')
edit(frame,'    std::sort(samples,samples+64);','    std::sort(samples,samples+64);\n    alf81::report(samples);')
edit(profiler,'    const auto count=detail?sorted.size()',r'''    if (alf81::enabled())
        std::fprintf(stderr,"ALF81 timestamp_frames=%llu gpu_interval_ms_avg=%.4f msaa2_pass_ms_avg=%.4f queue_gap_ms_avg=%.4f saturated=%llu failed=%llu\n",
            (unsigned long long)frames,sum/frames,(color2+depth2)/frames,gap/frames,
            (unsigned long long)saturated_marks,(unsigned long long)failed_samples);
    const auto count=detail?sorted.size()''')

# Pool Vulkan allocations only, never guest metadata, layout state, views or descriptors.
edit(ih,'#include <deque>', '''#include <deque>
#include <mutex>
#include "video_core/renderer_vulkan/policy81.h"''')
edit(ih,'        : allocator{std::exchange(other.allocator, VK_NULL_HANDLE)},',
     '        : device{other.device}, allocator{std::exchange(other.allocator, VK_NULL_HANDLE)},')
edit(ih,'image_ci{std::move(other.image_ci)} {}',
     'image_ci{std::move(other.image_ci)}, size_bytes{std::exchange(other.size_bytes,0)} {}')
edit(ih,'        image_ci = std::move(other.image_ci);',
     '        image_ci = std::move(other.image_ci);\n        size_bytes = std::exchange(other.size_bytes,0);')
edit(ih,'struct Image {','''struct ImagePool81 {
    std::mutex mutex;
    alf81::Retired<UniqueImage,32> retired;
    void recycle(UniqueImage& item, u64 tick, u64 completed);
    void acquire(UniqueImage& out, const vk::ImageCreateInfo& ci);
    void trim();
};

struct Image {''')
edit(ih,'Common::SlotVector<ImageView>& slot_image_views, const ImageInfo& info);',
     'Common::SlotVector<ImageView>& slot_image_views, const ImageInfo& info, ImagePool81* pool81=nullptr);')
edit(image,'Common::SlotVector<ImageView>& slot_image_views_, const ImageInfo& info_)',
     'Common::SlotVector<ImageView>& slot_image_views_, const ImageInfo& info_, ImagePool81* pool81)')
edit(image,'    backing->image.Create(image_ci);','''    if (pool81) pool81->acquire(backing->image,image_ci);
    if (!backing->image) backing->image.Create(image_ci);''')
edit(image,'UniqueImage::~UniqueImage() {','''void ImagePool81::recycle(UniqueImage& item, u64 tick, u64 completed) {
    const auto& ci=item.image_ci;
    if (!item || !item.size_bytes || item.size_bytes>8*alf81::MiB || ci.pNext ||
        ci.queueFamilyIndexCount || ci.initialLayout!=vk::ImageLayout::eUndefined ||
        ci.samples!=vk::SampleCountFlagBits::e1 ||
        (ci.usage & vk::ImageUsageFlagBits::eDepthStencilAttachment)) return;
    std::scoped_lock lock{mutex};
    if (alf81::pressure.load()!=0) return;
    retired.put(item,24*alf81::MiB,tick,completed);
    alf81::poolBytes.store(retired.bytes);
}
void ImagePool81::trim() {
    std::scoped_lock lock{mutex};
    retired.clear();
    alf81::poolBytes.store(0);
}
void ImagePool81::acquire(UniqueImage& out, const vk::ImageCreateInfo& ci) {
    if (!alf81::poolBytes.load() || ci.pNext || ci.queueFamilyIndexCount) return;
    std::scoped_lock lock{mutex};
    const bool hit=retired.take(out,[&](const UniqueImage& e) {
        const auto& a=e.image_ci;
        return e.allocator==out.allocator && e.device==out.device &&
            a.flags==ci.flags && a.imageType==ci.imageType && a.format==ci.format &&
            a.extent==ci.extent && a.mipLevels==ci.mipLevels && a.arrayLayers==ci.arrayLayers &&
            a.samples==ci.samples && a.tiling==ci.tiling && a.usage==ci.usage &&
            a.sharingMode==ci.sharingMode && a.initialLayout==ci.initialLayout;
    });
    alf81::poolBytes.store(retired.bytes);
    if (hit) alf81::add(alf81::reused);
}

UniqueImage::~UniqueImage() {''')
edit(image,'    ASSERT_MSG(result == VK_SUCCESS, "Failed allocating image with error {}",',
r'''    if (result!=VK_SUCCESS) {
        std::fprintf(stderr,"ALF81 image_alloc_failed format=%d extent=%ux%u samples=%u levels=%u layers=%u usage=%u\n",
            int(image_ci_unsafe.format),image_ci_unsafe.extent.width,image_ci_unsafe.extent.height,
            unsigned(image_ci_unsafe.samples),image_ci_unsafe.mipLevels,image_ci_unsafe.arrayLayers,
            unsigned(image_ci_unsafe.usage));
        alf81::stop("image-allocate",int(result),alf81::submitted.load());
    }
    alf81::add(alf81::created);
    ASSERT_MSG(result == VK_SUCCESS, "Failed allocating image with error {}",''')
edit(ch,'    Common::SlotVector<Image> slot_images;', '''    ImagePool81 pool81;
    alf81::Pressure residency81;
    Common::SlotVector<Image> slot_images;''')
edit(cache,'slot_images.insert(instance, runtime, slot_image_views, info);',
     'slot_images.insert(instance, runtime, slot_image_views, info, &pool81);',3)
edit(cache,'slot_images.insert(instance, runtime, slot_image_views, new_info);',
     'slot_images.insert(instance, runtime, slot_image_views, new_info, &pool81);')
edit(cache,'    scheduler.DeferOperation([this, image_id] {',
     '    scheduler.DeferOperation([this, image_id, tick81=scheduler.CurrentTick()] {')
edit(cache,'                slot_image_views.erase(image_view_id);\n            }\n        }\n        slot_images.erase(image_id);',
'''                slot_image_views.erase(image_view_id);
            }
            // Executed only after the scheduler retires the last referencing tick.
            pool81.recycle(backing.image,tick81,scheduler.AlfCompleted());
        }
        slot_images.erase(image_id);''')
edit(ch,'        u64 generation = ~0ULL;\n        ImageId image_id{};',
     '        u64 generation = ~0ULL;\n        u64 uid81{};\n        ImageId image_id{};')
edit(cache,'        const Image& image = slot_images[cached.image_id];',
     '        if (!IsLiveImage(cached.image_id,cached.uid81)) return false;\n        const Image& image = slot_images[cached.image_id];')
edit(cache,'        .generation = registry_generation.load(std::memory_order_relaxed),\n        .image_id = image_id,',
'''        .generation = registry_generation.load(std::memory_order_relaxed),
        .uid81 = image.image_uid,
        .image_id = image_id,''')
edit(cache,'        return cached.image_id;', '        alf81::add(alf81::hits);\n        return cached.image_id;')
edit(cache,'    // Create and register a new image\n    if (!image_id) {',
'''    // Count resolved lookups separately from fresh registrations.
    if (image_id) alf81::add(alf81::hits);
    else alf81::add(alf81::misses);
    // Create and register a new image
    if (!image_id) {''')

# Reuse the single usage/budget snapshot produced by the V5.6 overlay.
edit(cache,'        total_used_memory = instance.GetDeviceMemoryUsage(&current_budget);',
'''        total_used_memory = instance.GetDeviceMemoryUsage(&current_budget);
        alf81::used.store(total_used_memory);
        alf81::budget.store(current_budget);''')
edit(cache,'    if (total_used_memory < trigger_gc_memory) {\n        return;\n    }\n    std::scoped_lock lock{mutex};',
'''    const auto level81=residency81.update(total_used_memory,trigger_gc_memory,
                                            pressure_gc_memory,critical_gc_memory);
    alf81::pressure.store(level81);
    if (level81 && alf81::poolBytes.load()) pool81.trim();
    if (!level81 && trigger_gc_memory) return;
    // One allowance shared by clean and ordinary passes. Keep critical recovery available.
    alf81::Sweep sweep81 = level81>=3 ? alf81::Sweep{96,192*alf81::MiB} :
                           level81==2 ? alf81::Sweep{16,48*alf81::MiB} :
                                        alf81::Sweep{4,12*alf81::MiB};
    unsigned examined81=0;
    std::scoped_lock lock{mutex};''')
edit(cache,'        aggresive = allow_aggressive && total_used_memory >= critical_gc_memory;\n        ticks_to_destroy = aggresive ? 160 : pressured ? 80 : 16;',
     '        aggresive = allow_aggressive && total_used_memory >= critical_gc_memory;\n        ticks_to_destroy = aggresive ? 32 : pressured ? 80 : 160;')
edit(cache,'        if (clean_only && !scan_budget--) return true;',
'''        if (!sweep81.available() || ++examined81 > (level81==3 ? 1024u : 256u)) return true;
        if (clean_only && !scan_budget--) return true;''')
edit(cache,'        ++gc_evictions;\n        FreeImage(image_id);',
'''        ++gc_evictions;
        sweep81.spend(image.info.guest_size);
        alf81::add(alf81::evicted);
        FreeImage(image_id);''')
edit(cache,'    Gow3Stats::image_upload_bytes.fetch_add(image.info.guest_size, std::memory_order_relaxed);',
'''    u64 first81 = image.info.guest_size, end81 = 0, payload81 = 0;''')
edit(cache,'        const u32 extent_width = mip_pitch ? std::min(mip_pitch, width) : width;',
'''        first81=std::min<u64>(first81,mip_offset);
        end81=std::max<u64>(end81,u64(mip_offset)+mip_size);
        payload81+=mip_size;
        const u32 extent_width = mip_pitch ? std::min(mip_pitch, width) : width;''')
edit(cache,'''    const auto [in_buffer, in_offset] =
        buffer_cache.ObtainBufferForImage(image.info.guest_address, image.info.guest_size);''',
'''    // Tiled detiling indexes the entire resource. Linear one-layer images
    // can omit untouched prefix/suffix mips, preserving all relative offsets.
    const bool narrow81=!image.info.props.is_tiled && num_layers==1 &&
        !image.info.props.is_volume && !image.info.props.is_block &&
        end81<=image.info.guest_size && end81>first81 && first81%4096==0 &&
        image.info.num_bits && 128%image.info.num_bits==0;
    const u64 base81=narrow81 ? first81 : 0;
    const u64 span81=narrow81 ? end81-base81 : image.info.guest_size;
    Gow3Stats::image_upload_bytes.fetch_add(payload81,std::memory_order_relaxed);
    alf81::add(alf81::upload,payload81);
    const auto [in_buffer, in_offset] =
        buffer_cache.ObtainBufferForImage(image.info.guest_address+base81,span81);''')
edit(cache,'        copy.bufferOffset += offset;', '        copy.bufferOffset = copy.bufferOffset-base81+offset;')
edit(buffer,'    const auto staging = staging_pool.Request(size, VideoCore::MemoryType::HostUncached,\n                                              instance.StorageMinAlignment());',
'''    alf81::add(alf81::staging,size);
    const auto staging = staging_pool.Request(size, VideoCore::MemoryType::HostUncached,
                                              instance.StorageMinAlignment());''')
edit(buffer,'        constexpr u64 Chunk = 1_MB;\n        for (u64 offset = 0; offset < staging.size; offset += Chunk) {',
'''        // Cap dispatch overhead for streaming bursts. Keep the same copy queue,
        // flush ranges and WaitHostCopies fence, including the final partial chunk.
        const u64 Chunk = staging.size >= 16_MB ? 4_MB : 1_MB;
        for (u64 offset = 0; offset < staging.size; offset += Chunk) {''')

# Track attachment writes and stage changes even when layouts are identical.
edit(image,'vk::AccessFlagBits2::eMemoryWrite;',
'''vk::AccessFlagBits2::eMemoryWrite |
                    vk::AccessFlagBits2::eColorAttachmentWrite |
                    vk::AccessFlagBits2::eDepthStencilAttachmentWrite |
                    vk::AccessFlagBits2::eShaderStorageWrite;''',2)
edit(image,'last_state.access_mask == dst_mask && !is_write',
     'last_state.access_mask == dst_mask && last_state.pl_stage == dst_stage && !is_write')
edit(image,'        for (u32 mip : mips) {',
     '        const auto first81=barriers.size();\n        for (u32 mip : mips) {')
edit(image,'state.access_mask != dst_mask || is_write) {',
'''state.access_mask != dst_mask || state.pl_stage != dst_stage || is_write) {
                    // Merge contiguous layers only within this transition. Destination,
                    // image, aspect and queue ownership are constant in this call.
                    if (barriers.size()>first81) {
                        auto& prev=barriers.back();
                        auto& range=prev.subresourceRange;
                        if (range.baseMipLevel==mip && range.baseArrayLayer+range.layerCount==layer &&
                            prev.oldLayout==state.layout && prev.srcStageMask==state.pl_stage &&
                            prev.srcAccessMask==state.access_mask) {
                            ++range.layerCount;
                            state.layout=dst_layout;
                            state.access_mask=dst_mask;
                            state.pl_stage=dst_stage;
                            alf81::add(alf81::merged);
                            continue;
                        }
                    }''')
edit(runtime,'vk::AccessFlagBits2::eMemoryWrite | vk::AccessFlagBits2::eTransformFeedbackWriteEXT;',
'''vk::AccessFlagBits2::eMemoryWrite | vk::AccessFlagBits2::eTransformFeedbackWriteEXT |
        vk::AccessFlagBits2::eShaderStorageWrite;''')
edit(runtime,'vk::AccessFlagBits2::eUniformRead | vk::AccessFlagBits2::eShaderRead |',
'''vk::AccessFlagBits2::eUniformRead | vk::AccessFlagBits2::eShaderRead |
        vk::AccessFlagBits2::eShaderStorageRead |''')
edit(runtime,'    VideoCore::Image::BackingImage* new_backing;',
'''    // A driver-clamped guest sample change may already be physically 1x.
    // Preserve the actual image, contents and hazard history in that case.
    if (backing->image.image_ci.samples==vk::SampleCountFlagBits::e1 &&
        LiverpoolToVK::NumSamples(num_samples,image->supported_samples)==vk::SampleCountFlagBits::e1) {
        backing->num_samples=num_samples;
        alf81::add(alf81::backingSkips);
        return;
    }
    VideoCore::Image::BackingImage* new_backing;''')
edit(runtime,'    SetBackingSamples(dst, 1, false);\n    scheduler.EndRendering();',
'''    if (src==dst && src_range.base.layer==dst_range.base.layer &&
        src_range.base.level==dst_range.base.level &&
        src->backing->image.image_ci.samples==vk::SampleCountFlagBits::e1) {
        BeforeImageAccess();
        alf81::add(alf81::backingSkips);
        return; // Vulkan forbids an overlapping self-copy
    }
    SetBackingSamples(dst, 1, false);
    scheduler.EndRendering();''')
edit(resources,'    ASSERT(result == vk::Result::eSuccess);',
'''    if (result != vk::Result::eSuccess)
        alf81::stop("command-allocation",int(result),alf81::submitted.load());
    ASSERT(result == vk::Result::eSuccess);''')

# On OOM free only already retired, unreferenced images. Retry once with
# VMA's budget restriction still active. Never retry a lost device.
edit(ih,'struct UniqueImage {','struct ImagePool81;\nstruct UniqueImage {')
edit(ih,'    void Create(const vk::ImageCreateInfo& image_ci);',
     '    void Create(const vk::ImageCreateInfo& image_ci, ImagePool81* cache81=nullptr);')
edit(image,'void UniqueImage::Create(const vk::ImageCreateInfo& image_ci) {',
     'void UniqueImage::Create(const vk::ImageCreateInfo& image_ci, ImagePool81* cache81) {\n    alf81::guard();')
edit(image,'    if (!backing->image) backing->image.Create(image_ci);',
     '    if (!backing->image) backing->image.Create(image_ci,pool81);')
edit(image,'    if (result!=VK_SUCCESS) {',r'''    if (result==VK_ERROR_OUT_OF_DEVICE_MEMORY && cache81 && alf81::poolBytes.load()) {
        std::fprintf(stderr,"ALF81 image allocation result=%d trim_retired_then_retry=1\n",int(result));
        cache81->trim();
        alf81::guard();
        result=vmaCreateImage(allocator,&image_ci_unsafe,&alloc_ci,&unsafe_image,&allocation,&alloc_info);
    }
    if (result!=VK_SUCCESS) {''')

# Submission arrays have a hard four-semaphore limit, also in release builds.
sh=vk/'vk_scheduler.h'
include(sh)
edit(sh,'        ASSERT(num_wait_semas < wait_semas.size());',
'''        if (num_wait_semas>=wait_semas.size())
            alf81::stop("wait-capacity",0,alf81::submitted.load());''')
edit(sh,'        ASSERT(num_signal_semas < signal_semas.size());',
'''        if (num_signal_semas>=signal_semas.size())
            alf81::stop("signal-capacity",0,alf81::submitted.load());''')
edit(scheduler,'    Check(current_cmdbuf.end());',
'''    const auto end81=current_cmdbuf.end();
    if (end81!=vk::Result::eSuccess)
        alf81::stop("command-end",int(end81),signal_value,work_semaphore.KnownGpuTick());''')
edit(scheduler,'    Check(current_cmdbuf.begin(begin_info));',
'''    alf81::guard();
    const auto begin81=current_cmdbuf.begin(begin_info);
    if (begin81!=vk::Result::eSuccess)
        alf81::stop("command-begin",int(begin81),work_semaphore.CurrentTick(),work_semaphore.KnownGpuTick());''')
