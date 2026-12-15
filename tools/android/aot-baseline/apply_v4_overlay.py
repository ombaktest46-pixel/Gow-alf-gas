"""Add real launcher controls and an opt-in native scene mip bias."""
from pathlib import Path
import sys

def replace(path, before, after):
    text = path.read_text()
    if text.count(before) != 1:
        raise ValueError(f"Missing/ambiguous anchor: {path}: {before}")
    path.write_text(text.replace(before, after))

mode, root = sys.argv[1], Path(sys.argv[2])
if mode == "native":
    core = root / "gpu/shadps4/video_core"
    replace(core / "renderer_vulkan/vk_scheduler.cpp",
        "    constexpr u64 MaxAndroidInFlightSubmissions = 8;",
        """    static const u64 MaxAndroidInFlightSubmissions = [] {
        const char* opt = std::getenv("GOW3_ALF_SUBMIT_LIMIT");
        const u64 limit = opt && opt[0]=='1' && opt[1]=='\\0' ? 4 : 8;
        std::printf("ALF_V42 submission_limit=%llu\\n", static_cast<unsigned long long>(limit));
        return limit;
    }();""")

    # Exact-key memo expansions. OFF retains the upstream hash/index path.
    dense = core / "buffer_cache/ub2_dense_cpu_policy.h"
    replace(dense, "#include <cstdint>", "#include <cstdint>\n#include <cstdlib>")
    replace(dense, "std::array<Stamp, 4> stamps{};", "std::array<Stamp, 32> stamps{};")
    replace(dense, "return stamps[(reinterpret_cast<std::uintptr_t>(arena) >> 4) & 3];",
        """const auto key = reinterpret_cast<std::uintptr_t>(arena) >> 4;
        static const bool expanded = [] {
            const char* opt = std::getenv("GOW3_ALF_DENSE_CACHE");
            return opt && opt[0]=='1' && opt[1]=='\\0';
        }();
        return stamps[expanded ? ((key ^ (key >> 5) ^ (key >> 10)) & 31) : (key & 3)];""")
    replace(core / "renderer_vulkan/vk_rasterizer.h",
        "std::array<TargetMemo, 64> target_memo{};",
        "std::array<TargetMemo, 128> target_memo{};")
    replace(core / "texture_cache/texture_cache.h",
        "std::array<SamplerMemoEntry, 64> sampler_memo{};",
        "std::array<SamplerMemoEntry, 128> sampler_memo{};")
    replace(core / "renderer_vulkan/vk_rasterizer.cpp",
        "    auto& memo = target_memo[hash % target_memo.size()];",
        """    static const size_t alf_target_slots = [] {
        const char* opt = std::getenv("GOW3_ALF_TARGET_CACHE");
        return opt && std::strcmp(opt,"1")==0 ? size_t(128) : size_t(64);
    }();
    auto& memo = target_memo[hash % alf_target_slots];""")
    # Both lookup and retirement must use exactly the same index.
    cache_cpp = core / "texture_cache/texture_cache.cpp"
    text = cache_cpp.read_text()
    anchor = "sampler_memo[hash % sampler_memo.size()]"
    if text.count(anchor) != 2:
        raise ValueError("Expected sampler lookup and invalidation anchors")
    text = text.replace(anchor, "sampler_memo[hash % AlfSamplerSlots()]")
    anchor = "namespace VideoCore {\n"
    if text.count(anchor) != 1:
        raise ValueError("Expected unique namespace anchor")
    text = text.replace(anchor, """namespace VideoCore {
static size_t AlfSamplerSlots() {
    static const size_t slots = [] {
        const char* opt = std::getenv("GOW3_ALF_SAMPLER_CACHE");
        return opt && std::strcmp(opt,"1")==0 ? size_t(128) : size_t(64);
    }();
    return slots;
}
""")
    cache_cpp.write_text(text)
    # Optional A870-style single-prime command processor placement. Do not
    # infer CPU numbering: require read-only hardware frequency and a unique top tier.
    policy = root / "gpu/shim/gow3_ub2_cpu_policy.h"
    replace(policy, "struct Policy {", """inline bool SelectSinglePrime(const cpu_set_t& allowed, const Scores& scores, cpu_set_t& prime) {
    CPU_ZERO(&prime);
    if (CPU_COUNT(&allowed) < 4) return false;
    unsigned long long best=0, runner_up=0;
    int chosen=-1;
    for (int c=0;c<CPU_SETSIZE;++c) {
        if (!CPU_ISSET(c,&allowed)) continue;
        if (!scores[c]) return false;
        if (scores[c]>best) { runner_up=best; best=scores[c]; chosen=c; }
        else if (scores[c]>runner_up) runner_up=scores[c];
    }
    if (chosen<0 || !runner_up || best<=runner_up || best-runner_up<runner_up/10) return false;
    CPU_SET(chosen,&prime);
    return true;
}

struct Policy {""")
    replace(policy, "        Scores scores{};\n        for (const char* field", """        Scores scores{};
        const char* alf=std::getenv("GOW3_ALF_COMBAT_CPU");
        if (alf && std::strcmp(alf,"1")==0 &&
            ReadScores(result.allowed,"cpufreq/cpuinfo_max_freq",scores) &&
            SelectSinglePrime(result.allowed,scores,result.prime)) {
            result.enabled=true;
            result.source="alf-single-prime-frequency";
            return result;
        }
        for (const char* field""")
    replace(policy, '? "prime-pair" : "fallback"', '? (CPU_COUNT(&p.prime)==1 ? "single-prime" : "prime-pair") : "fallback"')
    # Release an optional single-prime pin when Android cuts its frequency cap.
    # Never change cpusets/governors; restore only the original permitted mask.
    replace(policy, "inline void SampleThread(const char* role, unsigned* recorder_spin_us = nullptr) {",
        """inline bool AlfPrimeCapped(unsigned long long limit, unsigned long long hardware) {
    return limit && hardware && limit < hardware - hardware / 4;
}
inline void SampleThread(const char* role, unsigned* recorder_spin_us = nullptr) {""")
    replace(policy, "        if (recorder_spin_us && limit && hardware) {",
        """        const auto& placement=Get();
        if (std::strcmp(role,"GpuComm")==0 && placement.enabled &&
            std::strcmp(placement.source,"alf-single-prime-frequency")==0 &&
            AlfPrimeCapped(limit,hardware)) {
            cpu_set_t current{};
            if (sched_getaffinity(0,sizeof(current),&current)==0 && SameMask(current,placement.prime)) {
                if (sched_setaffinity(0,sizeof(placement.allowed),&placement.allowed)==0) {
                    cpu_set_t effective{};
                    if (sched_getaffinity(0,sizeof(effective),&effective)==0)
                        Report(role,"alf-cap-release",effective,placement.source);
                }
            }
        }
        if (recorder_spin_us && limit && hardware) {""")
    # The same policy already restores named host workers' inherited masks.
    # Test its new selection rules alongside the existing two-prime tests.
    cpu_test = root / "tests/test_ub2_cpu_policy.cpp"
    replace(cpu_test, "    assert(!Get().enabled);", """    CPU_ZERO(&allowed);
    for (int c=4;c<8;++c) { CPU_SET(c,&allowed); scores[c]=2420000; }
    scores[7]=3200000;
    assert(SelectSinglePrime(allowed,scores,pair) && CPU_COUNT(&pair)==1 && CPU_ISSET(7,&pair));
    scores[6]=3200000; assert(!SelectSinglePrime(allowed,scores,pair));
    scores[6]=0; assert(!SelectSinglePrime(allowed,scores,pair));
    assert(AlfPrimeCapped(1401600,3187200));
    assert(!AlfPrimeCapped(3000000,3187200));
    assert(!AlfPrimeCapped(0,3187200));
    assert(!Get().enabled);""")
    # V5.1: enforce the explicit launcher mask on named host workers only.
    replace(policy, "inline void ApplyPrimeAffinity(const char* role) {", """inline bool AlfIntersectMask(const cpu_set_t& current, unsigned long requested, cpu_set_t& target) {
    CPU_ZERO(&target);
    for (int c=0;c<8;++c)
        if ((requested & (1ul<<c)) && CPU_ISSET(c,&current)) CPU_SET(c,&target);
    return CPU_COUNT(&target)>0;
}
inline void AlfRespectSelectedMask(const char* role) {
    const char* value=std::getenv("GOW3_ALF_CPU_MASK");
    if (!value || !*value) return;
    char* end=nullptr;
    const auto mask=std::strtoul(value,&end,16);
    if (*end || !mask || mask>255) return;
    cpu_set_t current{}, target{};
    if (sched_getaffinity(0,sizeof(current),&current)!=0) return;
    if (!AlfIntersectMask(current,mask,target)) {
        static thread_local bool reported=false;
        if (!reported) { Report(role,"alf-mask-unavailable",current,"launcher"); reported=true; }
        return;
    }
    if (SameMask(current,target)) {
        static thread_local bool reported=false;
        if (!reported) { Report(role,"alf-mask-already-applied",current,"launcher"); reported=true; }
        return;
    }
    if (sched_setaffinity(0,sizeof(target),&target)==0) {
        cpu_set_t actual{};
        if (sched_getaffinity(0,sizeof(actual),&actual)==0)
            Report(role,"alf-selected-mask",actual,"launcher");
    } else {
        static thread_local bool reported=false;
        if (!reported) { Report(role,"alf-mask-rejected",current,"launcher"); reported=true; }
    }
}
inline void ApplyPrimeAffinity(const char* role) {
    AlfRespectSelectedMask(role);""")
    replace(policy, "    const auto& p = Get();\n    if (!p.enabled) return;", """    AlfRespectSelectedMask(name);
    const auto& p = Get();
    if (!p.enabled) return;
    if (std::getenv("GOW3_ALF_CPU_MASK")) return;""")
    replace(policy, "    const auto cpu = Ns(CLOCK_THREAD_CPUTIME_ID);", """    AlfRespectSelectedMask(role);
    const auto cpu = Ns(CLOCK_THREAD_CPUTIME_ID);""")
    replace(policy, "        Scores scores{};", """        // Explicit user affinity takes precedence over automatic prime pinning.
        const char* split=std::getenv("GOW3_ALF_ROLE_SPLIT");
        if ((split && std::strcmp(split,"1")==0) || std::getenv("GOW3_ALF_CPU_MASK")) return result;
        Scores scores{};""")
    replace(cpu_test, "    assert(!Get().enabled);", """    CPU_ZERO(&allowed);
    for(int c=0;c<8;++c) CPU_SET(c,&allowed);
    assert(AlfIntersectMask(allowed,0xf0,pair) && CPU_COUNT(&pair)==4);
    assert(!CPU_ISSET(3,&pair) && CPU_ISSET(7,&pair));
    CPU_ZERO(&allowed); CPU_SET(3,&allowed);
    assert(!AlfIntersectMask(allowed,0xf0,pair));
    assert(!Get().enabled);""")
    # V5.1: partition only verified host thread roles within the current mask.
    # Discover tiers from hardware frequency, never assume CPU numbering.
    replace(policy, "inline void AlfRespectSelectedMask(const char* role) {", """inline bool AlfFullTopology(const cpu_set_t& allowed, const Scores& scores) {
    if (CPU_COUNT(&allowed)!=8) return false;
    unsigned long long low=~0ULL, high=0, mid=0;
    for(int c=0;c<8;++c) {
        if (!CPU_ISSET(c,&allowed) || !scores[c]) return false;
        if (scores[c]<low) low=scores[c];
        if (scores[c]>high) high=scores[c];
    }
    if (low==high) return false;
    int little=0, middle=0, prime=0;
    for(int c=0;c<8;++c) {
        if(scores[c]==low) ++little;
        else if(scores[c]==high) ++prime;
        else {
            if(mid && mid!=scores[c]) return false;
            mid=scores[c]; ++middle;
        }
    }
    return little==4 && middle==3 && prime==1 && mid>low && high>mid;
}
inline bool AlfRoleMask(const char* role,const cpu_set_t& allowed,const Scores& scores,cpu_set_t& target) {
    CPU_ZERO(&target);
    if (!AlfFullTopology(allowed,scores)) return false;
    unsigned long long low=scores[0],high=scores[0];
    for(int c=0;c<8;++c) {
        if(scores[c]<low) low=scores[c];
        if(scores[c]>high) high=scores[c];
    }
    const bool command=std::strcmp(role,"GpuComm")==0;
    const bool recorder=std::strcmp(role,"VkRecorder")==0 || std::strcmp(role,"gow3:VkRecorder")==0;
    const bool io=std::strcmp(role,"gow3:DriverCache")==0 || std::strcmp(role,"shadPS4:PipelineCacheIO")==0;
    if(!command && !recorder && !io) return false;
    for(int c=0;c<8;++c) {
        if((command && scores[c]>low) ||
           (recorder && scores[c]>low && scores[c]<high) ||
           (io && scores[c]==low)) CPU_SET(c,&target);
    }
    return CPU_COUNT(&target)>=3;
}
inline bool AlfRoleEnabled() {
    const char* opt=std::getenv("GOW3_ALF_ROLE_SPLIT");
    return opt && std::strcmp(opt,"1")==0;
}
inline unsigned long long ReadCpuFreq(int cpu,const char* field);
inline bool AlfCapAllowsPin(unsigned long long limit,unsigned long long maximum,bool already_pinned) {
    // Hysteresis: release below 75%, resume only above 85%.
    return limit && maximum && limit>=maximum*(already_pinned?75:85)/100;
}
inline void AlfApplyRole(const char* role) {
    if(!AlfRoleEnabled() || !std::getenv("BB_AOT")) return;
    const bool hot=std::strcmp(role,"GpuComm")==0 || std::strcmp(role,"VkRecorder")==0 ||
        std::strcmp(role,"gow3:VkRecorder")==0;
    const bool io=std::strcmp(role,"gow3:DriverCache")==0 || std::strcmp(role,"shadPS4:PipelineCacheIO")==0;
    if(!hot && !io) return;
    static const Scores scores=[] {
        Scores result{};
        cpu_set_t hardware{};
        for(int c=0;c<8;++c) CPU_SET(c,&hardware);
        if(!ReadScores(hardware,"cpufreq/cpuinfo_max_freq",result)) result.fill(0);
        return result;
    }();
    cpu_set_t leader{},current{},target{};
    if(sched_getaffinity(getpid(),sizeof(leader),&leader)!=0 ||
       sched_getaffinity(0,sizeof(current),&current)!=0) return;
    struct Placement {
        cpu_set_t baseline{}, last{};
        bool initialized=false, owned=false, reported=false;
    };
    static thread_local Placement state;
    if(!state.initialized || (state.owned && !SameMask(current,state.last)) ||
       (!state.owned && !SameMask(current,state.baseline))) {
        state.baseline=current;
        state.initialized=true;
        state.owned=false;
        state.reported=false;
    }
    // Respect both the current process allowance and explicit launcher selection.
    const char* selected=std::getenv("GOW3_ALF_CPU_MASK");
    if(selected && *selected) {
        char* end=nullptr;
        const auto requested=std::strtoul(selected,&end,16);
        cpu_set_t permitted{};
        if(*end || !requested || requested>255 || !AlfIntersectMask(leader,requested,permitted)) return;
        leader=permitted;
    }
    bool pin=AlfRoleMask(role,leader,scores,target);
    if(pin && hot) {
        for(int c=0;c<8;++c) {
            if(CPU_ISSET(c,&target) && CPU_ISSET(c,&state.baseline) &&
               !AlfCapAllowsPin(ReadCpuFreq(c,"scaling_max_freq"),scores[c],state.owned)) {
                pin=false;
                break;
            }
        }
    }
    if(pin) {
        for(int c=0;c<CPU_SETSIZE;++c)
            if(!CPU_ISSET(c,&state.baseline)) CPU_CLR(c,&target);
        if(CPU_COUNT(&target)<3) pin=false;
    }
    if(!pin) {
        // Only undo a pin installed by this policy; never expand an external mask.
        if(!state.owned) {
            if(!state.reported) { Report(role,"alf-role-balanced-fallback",current,"topology-or-clock"); state.reported=true; }
            return;
        }
        target=state.baseline;
        for(int c=0;c<CPU_SETSIZE;++c) if(!CPU_ISSET(c,&leader)) CPU_CLR(c,&target);
        if(!CPU_COUNT(&target)) return;
    }
    if(SameMask(current,target)) {
        if(!state.reported) { Report(role,pin?"alf-role-split":"alf-role-balanced",current,"adaptive"); state.reported=true; }
        return;
    }
    if(sched_setaffinity(0,sizeof(target),&target)!=0) {
        if(!state.reported) { Report(role,"alf-role-rejected",current,"adaptive"); state.reported=true; }
        return;
    }
    cpu_set_t actual{};
    if(sched_getaffinity(0,sizeof(actual),&actual)==0) {
        state.last=actual;
        state.owned=pin && !SameMask(actual,state.baseline);
        if(!state.owned) state.baseline=actual;
        state.reported=true;
        Report(role,pin?"alf-role-split":"alf-role-cap-release",actual,"adaptive");
    }
}
inline void AlfRespectSelectedMask(const char* role) {""")
    replace(policy, "    AlfRespectSelectedMask(role);\n    const auto& p = Get();", """    AlfRespectSelectedMask(role);
    AlfApplyRole(role);
    const auto& p = Get();
    if (AlfRoleEnabled()) return;""")
    replace(policy, "    AlfRespectSelectedMask(name);", """    AlfRespectSelectedMask(name);
    AlfApplyRole(name);
    if (AlfRoleEnabled()) return;""")
    replace(policy, "    AlfRespectSelectedMask(role);\n    const auto cpu = Ns", """    AlfRespectSelectedMask(role);
    AlfApplyRole(role);
    const auto cpu = Ns""")
    replace(cpu_test, "    assert(!Get().enabled);", """    CPU_ZERO(&allowed);
    for(int c=0;c<8;++c) { CPU_SET(c,&allowed); scores[c]=c<4?1800:c<7?2400:3200; }
    assert(AlfRoleMask("GpuComm",allowed,scores,pair) && CPU_COUNT(&pair)==4 && CPU_ISSET(7,&pair));
    assert(AlfRoleMask("gow3:VkRecorder",allowed,scores,pair) && CPU_COUNT(&pair)==3 && !CPU_ISSET(7,&pair));
    assert(AlfRoleMask("shadPS4:PipelineCacheIO",allowed,scores,pair) && CPU_COUNT(&pair)==4 && CPU_ISSET(0,&pair));
    assert(!AlfRoleMask("gow3:Copy0",allowed,scores,pair));
    assert(AlfFullTopology(allowed,scores));
    CPU_ZERO(&allowed); for(int c=4;c<8;++c) CPU_SET(c,&allowed);
    assert(!AlfRoleMask("GpuComm",allowed,scores,pair));
    assert(!AlfRoleMask("VkRecorder",allowed,scores,pair));
    assert(!AlfRoleMask("gow3:DriverCache",allowed,scores,pair));
    for(int c=0;c<8;++c) CPU_SET(c,&allowed);
    assert(!AlfCapAllowsPin(1401600,3187200,true));
    assert(!AlfCapAllowsPin(0,3187200,false));
    assert(AlfCapAllowsPin(2500000,3187200,true));
    assert(!AlfCapAllowsPin(2500000,3187200,false));
    assert(AlfCapAllowsPin(3000000,3187200,false));
    scores.fill(2000); assert(!AlfRoleMask("GpuComm",allowed,scores,pair));
    assert(!Get().enabled);""")
    # V5.1 opt-in: larger non-forced recording batches and fewer repeated
    # read-only draw classification checks. Mandatory kicks stay untouched.
    scheduler = core / "renderer_vulkan/vk_scheduler.cpp"
    replace(scheduler, "    if (!force && full_chunks.empty() && CurrentChunk().Size() < 32 * 1024) {",
        """    static const bool alf_batch = [] {
        const char* opt=std::getenv("GOW3_ALF_CPU_BATCH");
        return std::getenv("BB_AOT") && opt && std::strcmp(opt,"1")==0;
    }();
    const size_t alf_threshold=alf_batch ? 48 * 1024 : 32 * 1024;
    if (!force && full_chunks.empty() && CurrentChunk().Size() < alf_threshold) {
#ifdef __ANDROID__
        // Preserve upstream early handoff for outstanding host copies.
        // Other optional early kicks are suppressed in batch mode.
        if (alf_batch && host_copies_done.Value() >= host_copies_issued) return;
#endif""")
    replace(policy, "            *recorder_spin_us = limit * 5 < hardware * 4 ? 8u : 20u;",
        """            static const bool alf_spin=[] {
                const char* opt=std::getenv("GOW3_ALF_CPU_BATCH");
                return opt && std::strcmp(opt,"1")==0;
            }();
            *recorder_spin_us = alf_spin && limit < hardware/2 ? 4u :
                (limit * 5 < hardware * 4 ? 8u : 20u);""")
    # V5.1: preserve all readback, LRU age and budget safety rules.
    # Count actual evictions, not candidates that fail the existing checks.
    gc = core / "texture_cache/texture_cache.cpp"
    replace(gc, "    bool clean_only = false;", """    bool clean_only = false;
    static const bool alf_gc = [] {
        const char* opt=std::getenv("GOW3_ALF_GC_ACCOUNTING");
        return std::getenv("BB_AOT") && opt && std::strcmp(opt,"1")==0;
    }();
    size_t alf_skipped=0;
    const size_t alf_scan_limit=256;""")
    replace(gc, "        --num_deletions;\n        ResolveReadbacks", """        if (alf_gc && ++alf_skipped > alf_scan_limit) return true;
        if (!alf_gc) --num_deletions;
        ResolveReadbacks""")
    replace(gc, "        ++gc_evictions;\n        FreeImage(image_id);", """        if (alf_gc) --num_deletions;
        ++gc_evictions;
        FreeImage(image_id);""")
    replace(gc, "    total_used_memory -= Common::AlignUp(image.info.guest_size, 1024);",
        """    const auto released = Common::AlignUp(image.info.guest_size, 1024);
    // Driver usage snapshots can be smaller than guest allocation estimates.
    // Saturate instead of wrapping an unsigned counter into false pressure.
    total_used_memory = released <= total_used_memory ? total_used_memory - released : 0;""")
    pipeline = core / "renderer_vulkan/vk_pipeline_cache.cpp"
    replace(pipeline,
        "            if ((result != VK_SUCCESS && result != VK_INCOMPLETE) || size > bytes.size()) continue;",
        """            // Keep the previous valid checkpoint when a snapshot is incomplete.
            if (result != VK_SUCCESS || size < 32 || size > bytes.size()) continue;""")
    renderer = core / "renderer_vulkan/vk_rasterizer.cpp"
    replace(renderer, """    const bool pipelined = UseDrawPipe();
    if (pipelined && !FilterDrawPasses() &&
        !Gow3Toggle::Disabled(Gow3Toggle::PipelinedMemoryWrites)) {""",
        """    const bool pipelined = UseDrawPipe();
    const bool initial_pass = pipelined && FilterDrawPasses();
    if (pipelined && !initial_pass &&
        !Gow3Toggle::Disabled(Gow3Toggle::PipelinedMemoryWrites)) {""")
    replace(renderer, "    if (!pipelined || !FilterDrawPasses()) {",
        "    if (!initial_pass) {")
    replace(renderer,
        """    const bool world=mip_opt && scheduler.Ub2BindingMemoEnabled() &&
        stage.sw_stage==Shader::SwStage::Fragment && db_desc.first &&
        Regs().depth_control.depth_enable && !Regs().IsClipDisabled() &&
        !upscaler->Enabled() && !FrameCapture::Active();""",
        """    static const int alf_texture_level=[] {
        const char* opt=std::getenv("GOW3_ALF_VERY_LOW_TEXTURE");
        const int level=opt && opt[0]=='2' && opt[1]=='\\0' ? 4 :
            (opt && opt[0]=='1' && opt[1]=='\\0' ? 2 : 0);
        std::printf("ALF texture mode: %s (minimum mip target %d)\\n", level==4 ? "Extreme Low" : level==2 ? "Very Low" : "Original", level);
        return level;
    }();
    const bool scene=stage.sw_stage==Shader::SwStage::Fragment && db_desc.first &&
        Regs().depth_control.depth_enable && !Regs().IsClipDisabled() &&
        !FrameCapture::Active();
    const bool world=mip_opt && scheduler.Ub2BindingMemoEnabled() && scene &&
        !upscaler->Enabled();
    // Allow the explicit Alf quality override for depth-tested color scene
    // draws even when the spatial upscaler is active. No compute or depth samplers.
    const bool alf_scene=alf_texture_level>0 && scene && cb_descs[0].first;""")
    replace(renderer,
        """        const float texture_bias=world && !sampler.is_depth &&
            ssharp.mip_filter!=AmdGpu::MipFilter::None &&
            ssharp.xy_min_filter!=AmdGpu::Filter::Point ? 0.5f : 0.0f;
        const auto vk_sampler = texture_cache.GetSampler(ssharp, Regs().ta_bc_base,
            sampler.is_depth ? true : false, sampler.is_depth ? 0.0f : sampler_lod_bias+texture_bias);""",
        """        const bool filtered=!sampler.is_depth &&
            ssharp.mip_filter!=AmdGpu::MipFilter::None &&
            ssharp.xy_min_filter!=AmdGpu::Filter::Point;
        const int coarse=alf_scene && filtered ? alf_texture_level : 0;
        const float texture_bias=coarse ? float(coarse) : (world && filtered ? 0.5f : 0.0f);
        const auto vk_sampler = texture_cache.GetSampler(ssharp, Regs().ta_bc_base,
            sampler.is_depth ? true : false, sampler.is_depth ? 0.0f : sampler_lod_bias+texture_bias,
            coarse);""")
    cache = core / "texture_cache"
    replace(cache / "texture_cache.h",
        "bool is_depth, float extra_lod_bias = 0.0f);",
        "bool is_depth, float extra_lod_bias = 0.0f, int alf_coarse = 0);")
    replace(cache / "texture_cache.h", "        bool depth{};\n    };\n    std::array<SamplerMemoEntry",
        "        bool depth{};\n        int alf_coarse{};\n    };\n    std::array<SamplerMemoEntry")
    replace(cache / "texture_cache.cpp", "const bool is_depth, float extra_lod_bias) {",
        "const bool is_depth, float extra_lod_bias, int alf_coarse) {")
    replace(cache / "texture_cache.cpp",
        "u64(std::bit_cast<u32>(extra_lod_bias)));",
        "u64(std::bit_cast<u32>(extra_lod_bias)) | (u64(alf_coarse) << 32));")
    replace(cache / "texture_cache.cpp",
        "memo.depth == is_depth && memo.lod_bias_bits == bias_bits &&",
        "memo.depth == is_depth && memo.lod_bias_bits == bias_bits && memo.alf_coarse == alf_coarse &&")
    replace(cache / "texture_cache.cpp",
        "is_depth, extra_lod_bias);",
        "is_depth, extra_lod_bias, alf_coarse);")
    replace(cache / "texture_cache.cpp",
        "handle, bias_bits, is_depth};",
        "handle, bias_bits, is_depth, alf_coarse};")
    replace(cache / "sampler.h", "float extra_lod_bias = 0.0f);",
        "float extra_lod_bias = 0.0f, int alf_coarse = 0);")
    replace(cache / "sampler.cpp", "#include <algorithm>",
        "#include <algorithm>\n#include <atomic>\n#include <cstdio>")
    replace(cache / "sampler.cpp", "float extra_lod_bias) {",
        "float extra_lod_bias, int alf_coarse) {")
    replace(cache / "sampler.cpp",
        "instance.IsAnisotropicFilteringSupported() && (game_anisotropy || force_anisotropy);",
        "!alf_coarse && instance.IsAnisotropicFilteringSupported() && (game_anisotropy || force_anisotropy);")
    replace(cache / "sampler.cpp", "    const vk::SamplerCreateInfo sampler_ci = {",
        """    // A positive bias alone does not reliably affect explicit LOD sampling.
    // Clamp the minimum mip to two only where the guest permits that range.
    const float min_lod = alf_coarse
        ? std::max(sampler.MinLod(), std::min(float(alf_coarse), sampler.MaxLod()))
        : sampler.MinLod();
    if (alf_coarse) {
        static std::atomic<unsigned> total{0}, changed{0};
        const auto n=total.fetch_add(1, std::memory_order_relaxed)+1;
        if (min_lod > sampler.MinLod()) changed.fetch_add(1, std::memory_order_relaxed);
        if (n <= 8 || n % 128 == 0) {
            std::printf("ALF sampler v3: created=%u minMipRaised=%u guestMin=%.2f guestMax=%.2f effectiveMin=%.2f anisotropy=off\\n",
                n, changed.load(std::memory_order_relaxed), sampler.MinLod(), sampler.MaxLod(), min_lod);
        }
    }
    const vk::SamplerCreateInfo sampler_ci = {""")
    replace(cache / "sampler.cpp", ".minLod = sampler.MinLod(),", ".minLod = min_lod,")
    replace(cache / "sampler.cpp", ".minFilter = LiverpoolToVK::Filter(sampler.xy_min_filter),", ".minFilter = alf_coarse == 4 ? vk::Filter::eNearest : LiverpoolToVK::Filter(sampler.xy_min_filter),")
    replace(cache / "sampler.cpp", ".mipmapMode = LiverpoolToVK::MipFilter(sampler.mip_filter),", ".mipmapMode = alf_coarse == 4 ? vk::SamplerMipmapMode::eNearest : LiverpoolToVK::MipFilter(sampler.mip_filter),")
elif mode == "launcher":
    src = root / "android-launcher/app/src/main/java"
    home = src / "com/gow3/android/feature/home/HomeScreen.kt"
    game = src / "ro/cobrabm/fexdroid/GameActivity.java"
    from shutil import copy2
    copy2(Path(__file__).resolve().parent / "AlfAssetInventory.java", game.parent)
    replace(home,
        '        HomeSection(stringResource(R.string.home_section_video)) {',
        '''        if (supportsAot && !ro.cobrabm.fexdroid.GpuDriverManager.useMaliRuntime(context)) {
            HomeSection("ALF V5.1 • COMPLETE OPTIMIZATION") {
                val effects = listOf("patch_disable_ssao", "patch_disable_motion_blur",
                    "patch_disable_dof", "patch_disable_bloom", "disable_dynamic_shadows")
                fun update(values: Map<String, String>) {
                    if (!applyChanges(values)) Toast.makeText(context,
                        "Could not save graphics settings", Toast.LENGTH_SHORT).show()
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Very Low Texture (minimum mip 2)", Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = iniValues["alf_very_low_texture"] == "1", enabled = !aotBusy && !pkgInstallBusy,
                        onCheckedChange = { update(mapOf("alf_very_low_texture" to if (it) "1" else "0")) })
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Extreme Low Texture (minimum mip 4)", Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = iniValues["alf_very_low_texture"] == "2", enabled = !aotBusy && !pkgInstallBusy,
                        onCheckedChange = { update(mapOf("alf_very_low_texture" to if (it) "2" else "0")) })
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Original renderer texture LOD", Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = iniValues["ub2_texture_lod"] == "1", enabled = !aotBusy && !pkgInstallBusy,
                        onCheckedChange = { update(mapOf("ub2_texture_lod" to if (it) "1" else "0")) })
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Combat diagnostics (CPU/GPU waits)", Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = iniValues["perf_diagnostics"] == "1", enabled = !aotBusy && !pkgInstallBusy,
                        onCheckedChange = { update(mapOf("perf_diagnostics" to if (it) "1" else "0")) })
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Shader workers: 1 (lower CPU contention)", Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = iniValues["alf_one_shader_worker"] == "1", enabled = !aotBusy && !pkgInstallBusy,
                        onCheckedChange = { update(mapOf("alf_one_shader_worker" to if (it) "1" else "0")) })
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Fast readback (previous completed frame)", Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = iniValues["stale_readback"] != "0" && iniValues["deferred_readback"] != "0",
                        enabled = !aotBusy && !pkgInstallBusy,
                        onCheckedChange = { on -> update(mapOf("deferred_readback" to "1",
                            "stale_readback" to if (on) "1" else "0")) })
                }
                Text("Experimental A/B: CPU may see previous GPU readback data. Restart game to apply. Disable if lighting, effects or gameplay become incorrect.", color = LauncherColors.textMuted, fontSize = 12.sp)
                val v4Options = listOf(
                    "alf_dense_cache" to "Dense CPU cache (32 entries)",
                    "alf_target_cache" to "Render target cache (128 entries)",
                    "alf_sampler_cache" to "Sampler cache (128 entries)",
                    "alf_combat_cpu" to "Adaptive combat CPU boost (experimental)",
                    "alf_role_split" to "Adaptive CPU thread balance (Auto / All 8 cores)",
                    "alf_cpu_batch" to "CPU Ultra Lite (48 KiB recording batch, experimental)",
                    "alf_gc_accounting" to "Texture GC: count actual evictions (experimental)",
                    "alf_combat_fx" to "Mute weapon smoke / steam textures (experimental)",
                    "alf_ambient_fx" to "Mute decorative brazier steam / sparks (experimental)"
                )
                for ((key, title) in v4Options) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text(title, Modifier.weight(1f), color = LauncherColors.textPrimary)
                        Switch(checked = iniValues[key] == "1", enabled = !aotBusy && !pkgInstallBusy,
                            onCheckedChange = { on -> update(mapOf(key to if (on) "1" else "0")) })
                    }
                }
                Text("Cache expansions are individually opt-in and keep exact-key validation. Target/sampler caches require command-state cache enabled. FX switches generate reversible overlays only for verified original/V1/V2 archives; they mute four named textures, not emitters or geometry. Game files stay untouched. Keep WAD mods enabled; cached copies consume disk space. Disable FX if a combat cue disappears.", color = LauncherColors.textMuted, fontSize = 12.sp)
                HomeAction("Reset V4 experimental optimizations", iconRes = R.drawable.ic_tune,
                    enabled = !aotBusy && !pkgInstallBusy) {
                    update(v4Options.associate { it.first to "0" } + mapOf("alf_limit_submissions" to "0"))
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("WAD diagnosis (engine log)", Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = iniValues["alf_wad_trace"] == "1", enabled = !aotBusy && !pkgInstallBusy,
                        onCheckedChange = { on -> update(mapOf("alf_wad_trace" to if (on) "1" else "0")) })
                }
                Text("HUD reads engine WAD_STATS whenever present. No background Python watcher; the diagnostic switch only records the requested mode.", color = LauncherColors.textMuted, fontSize = 12.sp)
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Limit GPU in-flight submissions to 4 (experimental)", Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = iniValues["alf_limit_submissions"] == "1", enabled = !aotBusy && !pkgInstallBusy,
                        onCheckedChange = { on -> update(mapOf("alf_limit_submissions" to if (on) "1" else "0")) })
                }
                Text("Uses the existing timeline wait, with a smaller queue limit. May reduce FPS; OFF restores 8. Does not recover a lost device.", color = LauncherColors.textMuted, fontSize = 12.sp)
                var scanBusy by remember { mutableStateOf(false) }
                HomeAction("Scan game assets for modding", iconRes = R.drawable.ic_tune,
                    enabled = !scanBusy && !aotBusy && !pkgInstallBusy && gameDir != null) {
                    val dir = gameDir
                    if (dir != null) {
                        scanBusy = true
                        ro.cobrabm.fexdroid.AlfAssetInventory.scan(context.applicationContext, dir) { message ->
                            scanBusy = false
                            Toast.makeText(context, message, Toast.LENGTH_LONG).show()
                        }
                    }
                }
                Text("Read-only relative file names and sizes go into exported logs. No game file is changed or copied.", color = LauncherColors.textMuted, fontSize = 12.sp)
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Async shaders", Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = iniValues["async_shaders"] != "0",
                        enabled = !aotBusy && !pkgInstallBusy,
                        onCheckedChange = { on -> update(mapOf("async_shaders" to if (on) "1" else "0")) })
                }
                Text("A/B stability test: turn asynchronous shader work off without changing other settings. Restart game to apply.", color = LauncherColors.textMuted, fontSize = 12.sp)
                HomeAction("Restore combat scheduling (async / queue 2)", iconRes = R.drawable.ic_tune,
                    enabled = !aotBusy && !pkgInstallBusy) {
                    update(mapOf("async_shaders" to "1", "frames_queued" to "2",
                        "alf_one_shader_worker" to "0"))
                }
                HomeAction("Low effects preset • 424p / 30 FPS", iconRes = R.drawable.ic_tune,
                    enabled = !aotBusy && !pkgInstallBusy) {
                    update(effects.associateWith { "1" } + mapOf(
                        "patch_disable_soft_particles" to "1", "patch_msaa_1x" to "1",
                        "render_resolution" to "424p", "fps_limit" to "30", "engine_fps" to "60",
                        "perf_diagnostics" to "1"))
                }
                HomeAction("V5.1 Balanced CPU/GPU • Auto affinity • async OFF", iconRes = R.drawable.ic_tune,
                    enabled = !aotBusy && !pkgInstallBusy) {
                    if (ro.cobrabm.fexdroid.AlfCpuAffinity.select(context, 0)) {
                        update(mapOf("alf_role_split" to "1", "alf_combat_cpu" to "0",
                            "alf_cpu_batch" to "0", "async_shaders" to "0",
                            "alf_one_shader_worker" to "0", "alf_disable_early_kicks" to "1",
                            "alf_disable_binding_memo" to "0", "alf_disable_record_thread" to "0",
                            "alf_limit_submissions" to "0", "stale_readback" to "0",
                            "deferred_readback" to "1", "frames_queued" to "2",
                            "alf_dense_cache" to "1", "alf_target_cache" to "1",
                            "alf_sampler_cache" to "1"))
                    } else Toast.makeText(context, "Could not save Auto CPU affinity", Toast.LENGTH_SHORT).show()
                }
                Text("Balanced mode preserves resolution, FPS target and WAD settings. Full 4+3+1 topology is required for splitting; hot threads release their own pins when CPU caps are low. Restart game to apply.", color = LauncherColors.textMuted, fontSize = 12.sp)
                HomeAction("V5.1 stability preset • 424p / 60 FPS • async OFF", iconRes = R.drawable.ic_tune,
                    enabled = !aotBusy && !pkgInstallBusy) {
                    update(effects.associateWith { "1" } + mapOf(
                        "alf_very_low_texture" to "2", "patch_disable_soft_particles" to "1",
                        "patch_msaa_1x" to "1", "render_resolution" to "424p",
                        "fps_limit" to "60", "engine_fps" to "60",
                        "async_shaders" to "0", "frames_queued" to "2",
                        "alf_disable_binding_memo" to "0", "alf_disable_record_thread" to "0",
                        "alf_disable_early_kicks" to "1", "alf_wad_trace" to "0",
                        "load_mods" to "1", "alf_disable_file_mods" to "0",
                        "deferred_readback" to "1", "stale_readback" to "0",
                        "alf_dense_cache" to "1", "alf_target_cache" to "1", "alf_sampler_cache" to "1",
                        "alf_combat_cpu" to "0", "alf_combat_fx" to "0", "alf_ambient_fx" to "0",
                        "alf_texture_relief" to "0", "alf_limit_submissions" to "0",
                        "perf_diagnostics" to "1"))
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("MSAA 1x (guest patch)", Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = iniValues["patch_msaa_1x"] == "1", enabled = !aotBusy && !pkgInstallBusy,
                        onCheckedChange = { update(mapOf("patch_msaa_1x" to if (it) "1" else "0")) })
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Very Low Effects", Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = effects.all { iniValues[it] == "1" }, enabled = !aotBusy && !pkgInstallBusy,
                        onCheckedChange = { on -> update(effects.associateWith { if (on) "1" else "0" }) })
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Very Low Particles (disable soft particles)", Modifier.weight(1f), color = LauncherColors.textPrimary)
                    Switch(checked = iniValues["patch_disable_soft_particles"] == "1", enabled = !aotBusy && !pkgInstallBusy,
                        onCheckedChange = { update(mapOf("patch_disable_soft_particles" to if (it) "1" else "0")) })
                }
                Text("V4: mip 2/4, optional native cache capacities, adaptive CPU affinity and verified visual FX textures. Optional submission limit 4; original eviction policy preserved. Guest patches require validated signatures; recompile ARM64 when requested. Draw distance and object removal are not implemented.",
                    color = LauncherColors.textMuted, fontSize = 12.sp)
            }
        }
        HomeSection(stringResource(R.string.home_section_video)) {''')
    replace(game,
        '            GpuDriverManager.configureEnvironment(this,env);',
        '''            GpuDriverManager.configureEnvironment(this,env);
            if ("com.gow3.android.bionic.ub2".equals(getPackageName()) &&
                !GpuDriverManager.useMaliRuntime(this)) {
                if ("1".equals(setting("alf_one_shader_worker"))) env.put("GOW3_GPU_COMPILER_WORKERS","1");
                if ("1".equals(setting("alf_dense_cache"))) env.put("GOW3_ALF_DENSE_CACHE","1");
                if ("1".equals(setting("alf_target_cache"))) env.put("GOW3_ALF_TARGET_CACHE","1");
                if ("1".equals(setting("alf_sampler_cache"))) env.put("GOW3_ALF_SAMPLER_CACHE","1");
                if ("1".equals(setting("alf_combat_cpu"))) env.put("GOW3_ALF_COMBAT_CPU","1");
                if ("1".equals(setting("alf_role_split"))) env.put("GOW3_ALF_ROLE_SPLIT","1");
                if ("1".equals(setting("alf_cpu_batch"))) env.put("GOW3_ALF_CPU_BATCH","1");
                if ("1".equals(setting("alf_gc_accounting"))) env.put("GOW3_ALF_GC_ACCOUNTING","1");
                if ("1".equals(setting("alf_combat_fx"))) env.put("GOW3_ALF_COMBAT_FX","1");
                if ("1".equals(setting("alf_ambient_fx"))) env.put("GOW3_ALF_AMBIENT_FX","1");
                if ("1".equals(setting("alf_wad_trace"))) env.put("GOW3_ALF_WAD_TRACE","1");
                if ("1".equals(setting("alf_limit_submissions"))) env.put("GOW3_ALF_SUBMIT_LIMIT","1");
                String level=setting("alf_very_low_texture");
                if ("1".equals(level) || "2".equals(level)) env.put("GOW3_ALF_VERY_LOW_TEXTURE",level);
                android.util.Log.i("GoW3", "ALF_V4 async_shaders="+setting("async_shaders")+
                    " dense="+setting("alf_dense_cache")+" target="+setting("alf_target_cache")+
                    " sampler="+setting("alf_sampler_cache")+" combat_cpu="+setting("alf_combat_cpu")+
                    " combat_fx="+setting("alf_combat_fx")+" ambient_fx="+setting("alf_ambient_fx"));
            }''')
    # Retain the complete failing session across manual restart. Do not suppress
    # device lost, attempt to reuse dead Vulkan handles, or automatically loop.
    replace(game,
        "                        game=null;\n                        // run-gow3.sh exits 4",
        """                        if (code==23) {
                            try {
                                java.nio.file.Files.copy(new File(BASE,"logs/android-game.log").toPath(),
                                    new File(BASE,"logs/last-gpu-assertion.log").toPath(),
                                    java.nio.file.StandardCopyOption.REPLACE_EXISTING);
                            } catch (java.io.IOException ignored) {}
                        }
                        game=null;
                        // run-gow3.sh exits 4""")
else:
    raise ValueError(mode)
