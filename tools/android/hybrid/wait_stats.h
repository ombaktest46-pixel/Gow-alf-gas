#pragma once
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#ifdef __aarch64__
#include <arm_neon.h>
#endif

extern "C" uint64_t alf_wait_stats(const uint32_t*);
namespace alf58 {
inline uint64_t cpp_stats(const uint32_t* samples) {
#ifdef __aarch64__
    auto peak = vdupq_n_u32(0);
    auto slow = peak;
    for (int i = 0; i < 256; i += 4) {
        auto v = vld1q_u32(samples + i);
        peak = vmaxq_u32(peak, v);
        slow = vsubq_u32(slow, vcgeq_u32(v, vdupq_n_u32(1000)));
    }
    return (uint64_t(vmaxvq_u32(peak)) << 32) | vaddvq_u32(slow);
#else
    uint32_t peak = 0, slow = 0;
    for (int i = 0; i < 256; ++i) {
        peak = std::max(peak, samples[i]);
        slow += samples[i] >= 1000;
    }
    return (uint64_t(peak) << 32) | slow;
#endif
}

template<class Wait> inline void measure(Wait wait) {
    using namespace std::chrono;
    static const bool trace = [] {
        const char* flag = std::getenv("GOW3_ALF_WAIT_TRACE");
        return flag && flag[0] == '1';
    }();
    if (!trace) return wait();
    static thread_local uint32_t samples[256];
    static thread_local unsigned count;
    const auto start = steady_clock::now();
    wait();
    samples[count++] = std::min<int64_t>(UINT32_MAX,
        duration_cast<microseconds>(steady_clock::now() - start).count());
    if (count != 256) return;
    count = 0;
#ifdef ALF_RUST
    const auto stats = alf_wait_stats(samples);
#else
    const auto stats = cpp_stats(samples);
#endif
    std::fprintf(stderr, "ALF_WAIT n=256 peak_us=%u ge_1ms=%u\n",
                 unsigned(stats >> 32), unsigned(stats));
}
}
