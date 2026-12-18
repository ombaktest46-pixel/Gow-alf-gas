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
    if (small<(lowest?128u:512u) || large>small*2 || levels<2) return 0;
    unsigned mip=0;
    const unsigned limit=lowest?7:6, floor=lowest?16:64;
    while (mip<limit && mip+1<levels && (small>>(mip+1))>=floor) ++mip;
    return (large>>mip)<=128 ? mip : 0;
}
enum class Reason : unsigned { no_mip, format_unsupported, ui_protected, cutscene_video,
    render_target, incompatible_layout, character_exception, unknown, count };
inline std::atomic<unsigned> reasons[static_cast<unsigned>(Reason::count)]{};
inline void reject(Reason reason) {
    if (enabled()) reasons[static_cast<unsigned>(reason)].fetch_add(1,std::memory_order_relaxed);
}
constexpr unsigned requested(unsigned mode) { return mode==1?2:mode==2?4:mode==3?5:mode==4?7:0; }
inline unsigned requested() {
    static const unsigned value=[] {
        const char* v=std::getenv("ALF51_TEXTURE");
        return v && v[0]>='0' && v[0]<='4' && v[1]=='\0' ? requested(unsigned(v[0]-'0')) : 0u;
    }();
    return value;
}
inline unsigned actual(unsigned target,float guestMax,float guestMin) {
    if (!(guestMax>guestMin) || guestMax<1.f) return 0;
    const auto n=unsigned(std::min(float(target),guestMax));
    return float(n)>guestMin?n:0;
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
    if (!enabled() && !requested()) return;
    const auto n=bindings.exchange(0), h=high.exchange(0), s=skipped.exchange(0);
    const auto lastMax=maxClamp.exchange(0);
    std::fprintf(stderr,"ALF_EXP4_MIP bound=%u mip5plus=%u fallback=%u max_clamp=%u locks_avoided=%u absolute=%d\n",
                 n,h,s,lastMax,lockSavings.exchange(0),int(absolute()));
    std::fprintf(stderr,"ALF54_TARGET requested=%u actual_max=%u applied=%u\n",requested(),lastMax,n);
    std::fprintf(stderr,"ALF53_FALLBACK no_mip=%u format_unsupported=%u ui_protected=%u cutscene_video=%u render_target=%u incompatible_layout=%u character_exception=%u unknown=%u applied=%u\n",
        reasons[0].exchange(0),reasons[1].exchange(0),reasons[2].exchange(0),reasons[3].exchange(0),
        reasons[4].exchange(0),reasons[5].exchange(0),reasons[6].exchange(0),reasons[7].exchange(0),n);
}
}
