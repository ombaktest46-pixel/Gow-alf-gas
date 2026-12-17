"""V7 overlays run after the pinned V6 renderer has been prepared."""
from pathlib import Path
import sys
import shutil

root = Path(sys.argv[1])
here = Path(__file__).parent
base = root/'gpu/shadps4/video_core'
vk = base/'renderer_vulkan'

def edit(path, before, after, n=1):
    text = path.read_text()
    if text.count(before) != n:
        raise RuntimeError(f'{path}: expected {n} occurrences of {before!r}')
    path.write_text(text.replace(before, after))

# Keep all 64 staging handles alive through cancellation, until their GPU tick retires.
q = base/'texture_cache/readback_queue.h'
edit(q, '#include <deque>', '#include <array>\n#include <optional>\n#include <cstdlib>')
edit(q, 'std::deque<Entry> entries;', '''std::array<std::optional<Entry>, 64> slots{};
    unsigned head = 0, count = 0;
    Entry& at(unsigned i) { return *slots[(head+i)%64]; }
    const Entry& at(unsigned i) const { return *slots[(head+i)%64]; }''')
edit(q,'entries.size()', 'count',2)
edit(q,'for (const auto& entry : entries) {','for (unsigned i=0; i<count; ++i) {\n            const auto& entry = at(i);')
edit(q,'for (auto& entry : entries) {','for (unsigned i=0; i<count; ++i) {\n            auto& entry = at(i);',2)
edit(q,'entries.push_back({address, size, tick, std::move(payload)});',
     '''if (count >= slots.size()) std::abort();
        slots[(head+count)%64].emplace(address, size, tick, std::move(payload));
        ++count;''')
edit(q,'for (auto it = entries.rbegin(); it != entries.rend(); ++it) {',
     'for (unsigned i=count; i>0; --i) {\n            const auto* it = &at(i-1);')
edit(q,'!entries.empty()', 'count != 0')
edit(q,'entries.front()', 'at(0)',3)
edit(q,'entries.pop_front();','slots[head].reset();\n            head = (head+1)%64;\n            --count;')

# Only repeat the atomic max, never the Vulkan driver call on CAS contention.
sem=vk/'vk_semaphore.cpp'
text=sem.read_text()
start=text.index('    u64 this_tick{};')
end=text.index('\n}',start)
sem.write_text('#include <cstdio>\n#include <cstdlib>\n'+text[:start]+r'''    auto [result, counter] = instance.GetDevice().getSemaphoreCounterValue(*semaphore);
    if (result != vk::Result::eSuccess) {
        std::fprintf(stderr,"ALF70 timeline query failed result=%d known=%llu current=%llu\n",
            int(result), (unsigned long long)KnownGpuTick(), (unsigned long long)CurrentTick());
        std::fflush(stderr);
        std::abort(); // never publish an unverified timeline value
    }
    auto known = KnownGpuTick();
    while (known < counter && !gpu_tick.compare_exchange_weak(known, counter,
            std::memory_order_release, std::memory_order_relaxed)) {}''' + text[end:])
edit(sem,'    ASSERT_MSG(result == vk::Result::eSuccess, "Master semaphore wait failed at tick {}: {}",',
     r'''    if (result != vk::Result::eSuccess) {
        std::fprintf(stderr,"ALF70 timeline wait failed result=%d wanted=%llu known=%llu current=%llu\n",
            int(result), (unsigned long long)tick, (unsigned long long)KnownGpuTick(),
            (unsigned long long)CurrentTick());
        std::fflush(stderr);
        std::abort();
    }
    ASSERT_MSG(result == vk::Result::eSuccess, "Master semaphore wait failed at tick {}: {}",''')
scheduler=vk/'vk_scheduler.cpp'
edit(scheduler,'        std::fflush(stderr);\n    }\n    ASSERT_MSG(submit_result',
     '        std::fflush(stderr);\n        std::abort(); // no reuse of failed submissions\n    }\n    ASSERT_MSG(submit_result')

# GpuComm can use Android placement when lightly loaded. Never expand manual masks.
cpu=root/'gpu/shim/gow3_ub2_cpu_policy.h'
cpu.write_text('#include "../shadps4/video_core/renderer_vulkan/budget.h"\n'+cpu.read_text())
edit(cpu,'inline void AlfApplyRole(const char* role) {',
     'inline void AlfApplyRole(const char* role, bool request=true) {')
edit(cpu,'bool pin=AlfRoleMask(role,leader,scores,target);',
     'bool pin=request && AlfRoleMask(role,leader,scores,target);')
edit(cpu,'''    AlfApplyRole(role);
    const auto cpu = Ns(CLOCK_THREAD_CPUTIME_ID);''',
'''    const auto cpu = Ns(CLOCK_THREAD_CPUTIME_ID);
    static thread_local bool busy=true;
    if (last_wall && wall>last_wall && last_cpu && cpu>=last_cpu && !std::strcmp(role,"GpuComm") &&
        !std::getenv("GOW3_ALF_CPU_MASK") && std::getenv("GOW3_ALF_ADAPTIVE")) {
        busy = alf80::pressure.consume(unsigned(100*(cpu-last_cpu)/(wall-last_wall)),busy);
    }
    AlfApplyRole(role,busy);''')

for name in ('frame.h','budget.h'):
    shutil.copyfile(here/name,vk/name)
raster=vk/'vk_rasterizer.cpp'
cache=vk/'vk_pipeline_cache.cpp'
serial=vk/'vk_pipeline_serialization.cpp'
for path in (raster,cache,serial):
    path.write_text('#include "frame.h"\n'+path.read_text())
edit(raster,'    combat60::frame();','''    const auto issued = scheduler.CurrentTick()-1;
    const auto known = scheduler.AlfCompleted();
    alf70::frame(issued>known ? issued-known : 0);
    combat60::frame();''')
# Count successful lookups on the render thread. Publish in groups instead of a
# contended atomic read-modify-write per draw.
edit(cache, '    SeedWorkerCaches();\n    PublishShaders();\n    PublishGraphics();\n    PumpWarmUp();\n    used_prepared = nullptr;',
     '''    static thread_local unsigned local_hits=0;
    const auto hit=[] {
        if (++local_hits==64) {
            alf70::hits.fetch_add(64,std::memory_order_relaxed);
            local_hits=0;
        }
    };
    SeedWorkerCaches();
    PublishShaders();
    PublishGraphics();
    PumpWarmUp();
    used_prepared = nullptr;''')
edit(cache,'            used_prepared = prepared;', '            hit();\n            used_prepared = prepared;')
edit(cache,'        return last_graphics_pipeline;', '        hit();\n        return last_graphics_pipeline;')
anchor='    const auto [it, is_new] = graphics_pipelines.try_emplace(sel.graphics_key);'
edit(cache,anchor,anchor+'''
    if (!is_new) hit();
    const auto build_start=is_new ? std::chrono::steady_clock::now() : std::chrono::steady_clock::time_point{};''')
anchor='        RegisterPipelineData(sel.graphics_key, pipeline_hash, sdata);'
edit(cache,anchor,'''        alf70::misses.fetch_add(1,std::memory_order_relaxed);
        alf70::compile_us.fetch_add(unsigned(std::chrono::duration_cast<std::chrono::microseconds>(
            std::chrono::steady_clock::now()-build_start).count()),std::memory_order_relaxed);
''' + anchor)

# Bypass the empty inbox lock on the draw path. Producer owns the item until
# release-publication; the mutex still protects every actual move.
inbox=vk/'vk_warmup_inbox.h'
edit(inbox,'#include <deque>','#include <deque>\n#include <atomic>')
edit(inbox,'        items.push_back(std::move(item));','''        items.push_back(std::move(item));
        available.store(true,std::memory_order_release);''')
edit(inbox,'    std::vector<T> Take(std::size_t max) {','''    std::vector<T> Take(std::size_t max) {
        if (!available.load(std::memory_order_acquire)) return {};''')
edit(inbox,'        return out;', '''        available.store(!items.empty(),std::memory_order_release);
        return out;''')
edit(inbox,'    std::mutex mutex;', '    std::atomic<bool> available{false};\n    std::mutex mutex;')

# Optional blended pipeline priority uses only validated persisted keys.
# Preserve on-demand driver binaries and do not skip any guest draw.
edit(serial,'    WarmupInbox<Entry> read;', '''    WarmupInbox<Entry> read, effects;
    std::vector<Entry> staging; // GPU thread only, clear shared references after each drain
    std::vector<Built> published;
    bool prioritize = std::getenv("GOW3_ALF_PREWARM") != nullptr;''')
edit(serial,'    warm.read.Push(std::move(entry));','''    if (warm.prioritize && !entry.compute && entry.graphics_key.blend_controls[0].enable)
        warm.effects.Push(std::move(entry));
    else
        warm.read.Push(std::move(entry));''')
edit(serial,'    auto& warm = *background;\n    using namespace std::chrono_literals;',
     '''    auto& warm = *background;
    // Bound steady_clock calls when thousands of draws reuse the same pipelines.
    static thread_local unsigned poll = 0;
    if ((poll++ & 15u) != 0) return;
    using namespace std::chrono_literals;''')
edit(serial,'    for (auto& entry : warm.read.Take(32)) {','''    const unsigned limit = alf70::batch.load(std::memory_order_relaxed);
    const auto completed=warm.completed.load();
    const auto submitted=warm.submitted.load();
    const auto outstanding=submitted>completed ? submitted-completed : 0;
    if (outstanding>=limit*2) return;
    warm.effects.Append(warm.staging,limit*3/4);
    warm.read.Append(warm.staging,limit-warm.staging.size());
    warm.combat.Append(warm.staging,limit-warm.staging.size());
    warm.effects.Append(warm.staging,limit-warm.staging.size());
    for (auto& entry : warm.staging) {''')
edit(serial,'warm.reading || !warm.read.Empty()', 'warm.reading || !warm.effects.Empty() || !warm.read.Empty()')

edit(inbox,'''        if (!available.load(std::memory_order_acquire)) return {};
        std::scoped_lock lock{mutex};
        const std::size_t count = std::min(max, items.size());
        std::vector<T> out;
        out.reserve(count);''','''        std::vector<T> out;
        Append(out,max);
        return out;
    }
    void Append(std::vector<T>& out, std::size_t max) {
        if (!available.load(std::memory_order_acquire)) return;
        std::scoped_lock lock{mutex};
        const std::size_t count = std::min(max, items.size());
        out.reserve(out.size()+count);''')
edit(inbox,'        available.store(!items.empty(),std::memory_order_release);\n        return out;',
     '        available.store(!items.empty(),std::memory_order_release);')
edit(serial,'    for (auto& built : warm.built.Take(64)) {',
     '''    warm.built.Append(warm.published,64);
    for (auto& built : warm.published) {''')
edit(serial,'    if (now - warm.last_batch < 4ms) {',
     '    warm.published.clear();\n    if (now - warm.last_batch < 4ms) {')
edit(serial,'    if (now - warm.last_report >= 1s) {',
     '    warm.staging.clear();\n    if (now - warm.last_report >= 1s) {')

# Record only stage specialization IDs during input windows. No file IO during draws.
shutil.copyfile(here/'hints.h',vk/'hints.h')
for path in (raster,cache,serial):
    path.write_text('#include "hints.h"\n'+path.read_text())
combat=vk/'combat60.h'
combat.write_text('#include "hints.h"\n'+combat.read_text())
edit(combat,'    if (primed) window.push(f,event);',
     '''    if (primed) {
        window.push(f,event);
        alf70::hints.attack.store(window.left>=Window::N,std::memory_order_relaxed);
    }''')
anchor='        const auto* fragment=pipeline->GetStages()[u32(Shader::SwStage::Fragment)];'
edit(raster,anchor,anchor+'''
        if (pipeline->GetGraphicsKey().blend_controls[0].enable)
            alf70::hints.note(pipeline->GetGraphicsKey().stage_hashes[u32(Shader::SwStage::Fragment)]);''',2)
edit(cache,'PipelineCache::~PipelineCache() {','PipelineCache::~PipelineCache() {\n    alf70::hints.save();')
edit(serial,'WarmupInbox<Entry> read, effects;', 'WarmupInbox<Entry> read, effects, combat;')
edit(serial,'    if (warm.prioritize && !entry.compute && entry.graphics_key.blend_controls[0].enable)',
     '''    if (warm.prioritize && !entry.compute &&
        alf70::hints.match(entry.graphics_key.stage_hashes[u32(Shader::SwStage::Fragment)]))
        warm.combat.Push(std::move(entry));
    else if (warm.prioritize && !entry.compute && entry.graphics_key.blend_controls[0].enable)''')
edit(serial,'    warm.effects.Append(warm.staging,limit*3/4);',
     '''    warm.combat.Append(warm.staging,limit*3/4);
    warm.effects.Append(warm.staging,limit*3/4-warm.staging.size());''')
edit(serial,'warm.reading || !warm.effects.Empty()', 'warm.reading || !warm.combat.Empty() || !warm.effects.Empty()')

shutil.copyfile(here/'checkpoint.h',vk/'checkpoint.h')
cache.write_text('#include "checkpoint.h"\n'+cache.read_text())
# V8 applies to the renderer actually checked out by CI.
edit(cache, r'''            size_t size = 0;
            {
                std::scoped_lock lock{mutex};
                auto result = api.vkGetPipelineCacheData(device, caches[index], &size, nullptr);
                if (result != VK_SUCCESS || size < 32 || size > DriverCacheFile::MaxBytes) continue;
                bytes.resize(size);
                result = api.vkGetPipelineCacheData(device, caches[index], &size, bytes.data());
                // A partial snapshot must not replace a valid on-disk cache.
                if (result != VK_SUCCESS || size < 32 || size > bytes.size()) continue;
                bytes.resize(size);
            }
''', r'''            {
                std::scoped_lock lock{mutex};
                if (!alf80::snapshot(bytes, DriverCacheFile::MaxBytes,
                        [&](size_t* size, void* data) {
                            return api.vkGetPipelineCacheData(device, caches[index], size, data);
                        }, VK_SUCCESS, VK_INCOMPLETE)) continue;
            }
''')
edit(cache, r'''    if (created_cache.result != vk::Result::eSuccess && !driver_data.empty())
        created_cache = instance.GetDevice().createPipelineCacheUnique({});
    auto [cache_result, cache] = std::move(created_cache);
    if (cache_result == vk::Result::eSuccess && !driver_data.empty())
''', r'''    const bool restored_driver_cache =
        created_cache.result == vk::Result::eSuccess && !driver_data.empty();
    if (created_cache.result != vk::Result::eSuccess && !driver_data.empty()) {
        LOG_WARNING(Render_Vulkan, "Driver pipeline cache rejected; starting with empty cache");
        created_cache = instance.GetDevice().createPipelineCacheUnique({});
    }
    auto [cache_result, cache] = std::move(created_cache);
    if (restored_driver_cache)
''')
edit(cache, r'''size, index);''', r'''bytes.size(), index);''')

# Retry only the dependent shader jobs through the existing synchronous path.
edit(cache, r'''bool PipelineCache::AsyncCompilation() const {''', r'''static thread_local bool alf_sync_retry = false;
bool PipelineCache::AsyncCompilation() const {
    if (alf_sync_retry) return false;''')
edit(cache, r'''        if (sel.compilation_pending) {
            ++g_gow3_pending_draws;
        }
        return nullptr;''', r'''        if (!sel.compilation_pending) return nullptr;
        ++g_gow3_pending_draws;
        struct RetryScope {
            bool prior = std::exchange(alf_sync_retry, true);
            ~RetryScope() { alf_sync_retry = prior; }
        } retry;
        if (!RefreshGraphicsKey(sel)) return nullptr;''')
edit(cache, r'''it_pgm->second->modules.empty() &&
        !it_pgm->second->compilation_failed)''', r'''it_pgm->second->modules.empty() &&
        !it_pgm->second->pending)''')
edit(cache, r'''if (program->pending || std::ranges::find(program->failed_permutations, spec) !=
                                    program->failed_permutations.end())''', r'''if (program->pending || (compile_async &&
            std::ranges::find(program->failed_permutations, spec) != program->failed_permutations.end()))''')
edit(cache, r'''                build->failure_logged = true;''', r'''                it = pending_graphics.erase(it);
                continue;''')
edit(cache, r'''        ++g_gow3_pending_draws;
        return nullptr;''', r'''        // Fall through on saturation or worker failure. Never drop the draw.
        if (auto job = pending_graphics.find(sel.graphics_key); job != pending_graphics.end()) {
            {
                PhaseTimer waiting{g_gow3_compile_wait_ns};
                job->second->job.Wait();
            }
            PublishGraphics();
            if (auto ready = graphics_pipelines.find(sel.graphics_key); ready != graphics_pipelines.end())
                return remember_pipeline(ready->second.get());
        }''')
edit(cache, r'''            return remember_pipeline(found->second.get());''', r'''            hit();
            return remember_pipeline(found->second.get());''')

# Release the submission mutex before waking the GPU thread on both queues.
liverpool=base/'amdgpu/liverpool.cpp'
edit(liverpool, r'''    std::scoped_lock lk{submit_mutex};
    ++num_submits;
    work_retired = false;
    submit_cv.notify_one();''', r'''    {
        std::scoped_lock lk{submit_mutex};
        ++num_submits;
        work_retired = false;
    }
    submit_cv.notify_one();''')
edit(liverpool, r'''    std::scoped_lock lk{submit_mutex};
    num_mapped_queues = std::max(num_mapped_queues, gnm_vqid + 1);
    ++num_submits;
    work_retired = false;
    submit_cv.notify_one();''', r'''    {
        std::scoped_lock lk{submit_mutex};
        num_mapped_queues = std::max(num_mapped_queues, gnm_vqid + 1);
        ++num_submits;
        work_retired = false;
    }
    submit_cv.notify_one();''')
edit(scheduler, r'''void Scheduler::Wait(u64 tick, std::source_location caller, u64 submit_ns) {''', r'''void Scheduler::Wait(u64 tick, std::source_location caller, u64 submit_ns) {
    if (work_semaphore.IsFree(tick) && !submit_ns) return;''')

texture=base/'texture_cache/texture_cache.cpp'
# Limit clean scans too, including skipped dirty candidates.
edit(texture, r'''    const auto clean_up = [&](ImageId image_id) {''', r'''    unsigned scan_budget = 0;
    const auto clean_up = [&](ImageId image_id) {
        if (clean_only && !scan_budget--) return true;''')
edit(texture, r'''    if (low_memory && total_used_memory >= pressure_gc_memory) {''', r'''    if (total_used_memory >= pressure_gc_memory) {
        scan_budget = low_memory ? 512 : 128;''')
edit(texture, r'''        const u64 min_age = aggresive ? 4 : 12;''', r'''        const u64 min_age = low_memory ? (aggresive ? 4 : 12) : (aggresive ? 32 : 64);''')
edit(texture, r'''        num_deletions = aggresive ? 96 : 32;''', r'''        num_deletions = low_memory ? (aggresive ? 96 : 32) : (aggresive ? 24 : 8);''')

# Skip attachment conversions for drivers without AMD mixed samples.
graphics=vk/'vk_graphics_pipeline.cpp'
edit(graphics, r'''    std::ranges::transform(key.color_samples, color_samples.begin(), [&instance](u8 num_samples) {
        return num_samples ? LiverpoolToVK::NumSamples(num_samples, instance.GetColorSampleCounts())
                           : vk::SampleCountFlagBits::e1;
    });
    const vk::AttachmentSampleCountInfoAMD mixed_samples = {
        .colorAttachmentCount = key.num_color_attachments,
        .pColorAttachmentSamples = color_samples.data(),
        .depthStencilAttachmentSamples =
            LiverpoolToVK::NumSamples(key.depth_samples, instance.GetDepthSampleCounts()),
    };

''', r'''    const bool mixed_supported = instance.IsMixedDepthSamplesSupported();
    vk::AttachmentSampleCountInfoAMD mixed_samples{};
    if (mixed_supported) {
        std::ranges::transform(key.color_samples, color_samples.begin(), [&instance](u8 num_samples) {
            return num_samples ? LiverpoolToVK::NumSamples(num_samples, instance.GetColorSampleCounts())
                               : vk::SampleCountFlagBits::e1;
        });
        mixed_samples = vk::AttachmentSampleCountInfoAMD{
            .colorAttachmentCount = key.num_color_attachments,
            .pColorAttachmentSamples = color_samples.data(),
            .depthStencilAttachmentSamples =
                LiverpoolToVK::NumSamples(key.depth_samples, instance.GetDepthSampleCounts()),
        };
    }

''')
edit(graphics, r'''instance.IsMixedDepthSamplesSupported() ? &mixed_samples''', r'''mixed_supported ? &mixed_samples''')

liverpool.write_text('#include "../renderer_vulkan/budget.h"\n'+liverpool.read_text())
edit(liverpool,'        while (num_submits || num_commands) {',
'''        while (num_submits || num_commands) {
#ifdef __ANDROID__
            alf80::pressure.observe(num_submits.load(std::memory_order_relaxed));
#endif''')
edit(cache, r'''            program->last_used = index;''', r'''            program->last_used = index;
            ++alf70::shader_hits;''')
edit(cache, r'''        module = it->module;''', r'''        module = it->module;
        ++alf70::shader_hits;''')
edit(cache, r'''            program->AddPermut(build->module, std::move(build->spec));''', r'''            program->AddPermut(build->module, std::move(build->spec));
            ++alf70::shader_builds;''')
edit(cache, r'''        new_program->AddPermut(module, std::move(spec));''', r'''        new_program->AddPermut(module, std::move(spec));
        ++alf70::shader_builds;''')
edit(cache, r'''        program->AddPermut(module, std::move(spec));''', r'''        program->AddPermut(module, std::move(spec));
        ++alf70::shader_builds;''')
edit(cache, r'''        build->pipeline->PublishStages(build->live_infos);''', r'''        build->pipeline->PublishStages(build->live_infos);
        ++alf70::async_pipelines;''')
