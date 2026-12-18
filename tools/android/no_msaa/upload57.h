#pragma once
#include <algorithm>
#include <atomic>
#include <cstdint>
#include <cstdio>

namespace alf57 {
using U=std::uint64_t;
constexpr U MiB=1024ULL*1024;
constexpr unsigned wave(unsigned selected,unsigned adaptive,unsigned pressure) {
    if(selected) return selected;
    return std::clamp(adaptive,8u,pressure>=3?8u:pressure==2?16u:32u);
}
// Drain only host-copy work; do not submit or wait GPU here.
constexpr bool drain(U queued,U size,U cap) {
    return queued && (queued>=cap || size>cap-queued);
}
constexpr bool narrowBlock(bool tiled,bool volume,bool depth,unsigned layers,
                          unsigned bits,U first,U end,U total) {
    return !tiled && !volume && !depth && layers==1 && (bits==64 || bits==128) &&
        first%4096==0 && end>first && end<=total && (first || end<total);
}
inline std::atomic<U> payload{}, staging{}, detile{}, saved{}, reused{}, oversize{}, peak{};
inline void high(std::atomic<U>& out,U value) {
    auto old=out.load(std::memory_order_relaxed);
    while(old<value && !out.compare_exchange_weak(old,value,std::memory_order_relaxed)) {}
}
inline void flip() { high(peak,payload.exchange(0,std::memory_order_relaxed)); }
inline void report(unsigned cap) {
    std::fprintf(stderr,"ALF57_UPLOAD peak_flip_mip_bytes=%llu staging_bytes=%llu detile_bytes=%llu staging_saved=%llu existing_hash_skipped_bytes=%llu oversize_requests=%llu wave_mb=%u\n",
        (unsigned long long)peak.exchange(0),(unsigned long long)staging.exchange(0),
        (unsigned long long)detile.exchange(0),(unsigned long long)saved.exchange(0),
        (unsigned long long)reused.exchange(0),(unsigned long long)oversize.exchange(0),cap);
}
}
