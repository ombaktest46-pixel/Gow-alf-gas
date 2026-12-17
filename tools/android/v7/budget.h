#pragma once
#include <algorithm>
#include <cstdint>
#ifdef __aarch64__
#include <arm_neon.h>
#endif

extern "C" uint32_t alf70_budget(const uint32_t*, uint32_t, uint32_t);
namespace alf70 {
inline unsigned cpp_budget(const uint32_t* frames, uint32_t target, unsigned backlog) {
    if (!frames || !target) return 4;
    auto limit = target + std::min(UINT32_MAX - target, target/4);
#ifdef __aarch64__
    auto count = vdupq_n_u32(0);
    for (int i=0; i<64; i+=4)
        count = vsubq_u32(count, vcgtq_u32(vld1q_u32(frames+i), vdupq_n_u32(limit)));
    unsigned late = vaddvq_u32(count);
#else
    unsigned late = 0;
    for (int i=0; i<64; ++i) late += frames[i]>limit;
#endif
    return late>=16 || backlog>=6 ? 4 : late>=4 || backlog>=3 ? 12 : 32;
}
inline bool saturated(unsigned utilization, bool active) {
    return utilization >= (active ? 72u : 90u);
}
}
