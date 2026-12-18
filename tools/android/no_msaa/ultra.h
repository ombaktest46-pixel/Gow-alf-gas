#pragma once
#include <algorithm>
#include <atomic>
#include <cstdio>
#include <cstdlib>
#include <cstring>

namespace ultra4 {
inline bool enabled() {
    static const bool value=[] {
        const char* v=std::getenv("ALF4_MIP");
        return v && std::strcmp(v,"1")==0;
    }();
    return value;
}
inline bool absolute() {
    static const bool active=[] {
        const char* v=std::getenv("ALF5_ABSOLUTE");
        return v && std::strcmp(v,"1")==0;
    }();
    return active;
}
// A sampler can serve more than one image. Only apply a common safe level.
// Avoid arrays, non-normalized reads, single-level atlases and narrow strips.
constexpr unsigned level(unsigned width,unsigned height,unsigned levels,bool lowest=false) {
    const unsigned small=std::min(width,height), large=std::max(width,height);
    if (small<512 || large>small*2 || levels<2) return 0;
    unsigned mip=0;
    const unsigned limit=lowest?7:6, floor=lowest?16:64;
    while (mip<limit && mip+1<levels && (small>>(mip+1))>=floor) ++mip;
    return (large>>mip)<=128 ? mip : 0;
}
inline std::atomic<unsigned> bindings{}, high{}, skipped{};
inline std::atomic<unsigned> maxClamp{}, lockSavings{};
inline void record(unsigned count,unsigned raised,unsigned highCount,unsigned highest) {
    if (raised) bindings.fetch_add(raised,std::memory_order_relaxed);
    if (highCount) high.fetch_add(highCount,std::memory_order_relaxed);
    if (count>raised) skipped.fetch_add(count-raised,std::memory_order_relaxed);
    if (count>1) lockSavings.fetch_add(count-1,std::memory_order_relaxed);
    unsigned old=maxClamp.load(std::memory_order_relaxed);
    while (old<highest && !maxClamp.compare_exchange_weak(old,highest,std::memory_order_relaxed)) {}
}
inline void report() {
    if (!enabled()) return;
    const auto n=bindings.exchange(0), h=high.exchange(0), s=skipped.exchange(0);
    std::fprintf(stderr,"ALF_EXP4_MIP bound=%u mip5plus=%u fallback=%u max_clamp=%u locks_avoided=%u absolute=%d\n",
                 n,h,s,maxClamp.exchange(0),lockSavings.exchange(0),int(absolute()));
}
}
