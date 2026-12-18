#pragma once
#include <algorithm>
namespace alf60stable {
// Explicit user queue takes precedence. Low latency is only an Auto policy.
// Capacity remains a hard bound, including devices with a single image.
constexpr unsigned queue(unsigned requested,unsigned automatic,unsigned capacity,bool low) {
    return std::min(requested ? requested : low ? 1u : std::max(1u,automatic),
                    std::max(1u,capacity));
}
}
