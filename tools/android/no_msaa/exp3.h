#pragma once
#include <algorithm>
#include <cstdint>
namespace alfms {
// One owner per Android buffer, independent of swapchain size and the guest frame cap.
template<class Timeline>
struct PresentUse {
    Timeline* owner{};
    std::uint64_t tick{};
    void submitted(Timeline* next, std::uint64_t value) {
        owner = next;
        tick = value;
    }
    void retire() {
        if (owner && !owner->IsFree(tick)) owner->Wait(tick);
        owner = nullptr;
        tick = 0;
    }
};
constexpr unsigned layers(unsigned base, unsigned count, unsigned available) {
    return base < available ? std::min(count, available - base) : 0;
}
constexpr unsigned mip(unsigned extent, unsigned level) {
    return level >= 32 ? 1u : std::max(1u, extent >> level);
}
constexpr bool overlaps(unsigned a, unsigned b, unsigned n) {
    return (a>b ? a-b : b-a)<n;
}
constexpr unsigned copyIndex(unsigned a, unsigned b, unsigned n, unsigned i) {
    return b>a ? n-1-i : i;
}
}
