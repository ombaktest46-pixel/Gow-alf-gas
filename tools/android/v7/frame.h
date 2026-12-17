#pragma once
#include "budget.h"
#include <atomic>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <thread>
#include <sys/resource.h>

namespace alf70 {
inline std::atomic<unsigned> batch{12};
inline std::atomic<unsigned> misses{}, hits{}, compile_us{};
// GPU thread only. Worker snapshots do not count as draw-time lookups.
inline thread_local unsigned shader_hits{}, shader_builds{}, async_pipelines{};
inline unsigned target() {
    static const unsigned fps=[] {
        const char* value=std::getenv("GOW3_ALF_FPS");
        unsigned n=value?std::atoi(value):60;
        return n==30 || n==45 || n==120 || n==240 ? n : 60u;
    }();
    return fps;
}
inline void frame(uint64_t pending) {
    using namespace std::chrono;
    static thread_local steady_clock::time_point last{}, deadline{};
    auto now=steady_clock::now();
    // The guest supports 60 Hz. Only the explicit 45 profile needs a renderer cap.
    if (target()==45) {
        const auto period=nanoseconds(1000000000/45);
        if (deadline>now) {
            std::this_thread::sleep_until(deadline);
            now=steady_clock::now();
        }
        deadline=std::max(deadline+period,now+period/2);
    }
    const auto gap=duration_cast<microseconds>(now-last).count();
    const bool first=last==steady_clock::time_point{};
    last=now;
    if (first) return;
    static thread_local uint32_t samples[64];
    static thread_local unsigned count=0, peak=0;
    samples[count++]=uint32_t(std::clamp<int64_t>(gap,0,UINT32_MAX));
    peak=std::max(peak,unsigned(std::min<uint64_t>(pending,64)));
    if (count!=64) return;
    count=0;
    const unsigned budget=1000000/target();
#ifdef ALF_RUST
    unsigned limit=alf70_budget(samples,budget,peak);
    const char* backend="rust-ffi";
    if (limit!=4 && limit!=12 && limit!=32) {
        limit=cpp_budget(samples,budget,peak);
        backend="cpp-fallback";
    }
#else
    unsigned limit=cpp_budget(samples,budget,peak);
    const char* backend="cpp";
#endif
    batch.store(limit,std::memory_order_relaxed);
    std::sort(samples,samples+64);
    rusage usage{};
    getrusage(RUSAGE_SELF,&usage);
    std::fprintf(stderr,"ALF80 frames=64 target=%u median_us=%llu p95_us=%u p99_us=%u max_us=%u pending_est=%u warm_batch=%u policy=%s graphics_hits_batched=%u misses=%u build_us=%u shader_hits=%u shader_builds=%u async_pipelines=%u maxrss_kib=%ld\n",
        target(),(samples[31]+uint64_t(samples[32]))/2ull,samples[60],samples[63],samples[63],peak,limit,backend,
        hits.exchange(0),misses.exchange(0),compile_us.exchange(0),shader_hits,shader_builds,async_pipelines,long(usage.ru_maxrss));
    shader_hits=shader_builds=async_pipelines=0;
    peak=0;
}
}
