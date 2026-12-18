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
// A sampler can serve more than one image. Only apply a common safe level.
// Avoid arrays, non-normalized reads, single-level atlases and narrow strips.
constexpr unsigned level(unsigned width,unsigned height,unsigned levels) {
    const unsigned small=std::min(width,height), large=std::max(width,height);
    if (small<512 || large>small*2 || levels<2) return 0;
    unsigned mip=0;
    while (mip<6 && mip+1<levels && (small>>(mip+1))>=64) ++mip;
    return (large>>mip)<=128 ? mip : 0;
}
inline std::atomic<unsigned> bindings{}, high{}, skipped{};
inline void report() {
    if (!enabled()) return;
    const auto n=bindings.exchange(0), h=high.exchange(0), s=skipped.exchange(0);
    std::fprintf(stderr,"ALF_EXP4_MIP bound=%u mip56=%u fallback=%u\n",n,h,s);
}
}
