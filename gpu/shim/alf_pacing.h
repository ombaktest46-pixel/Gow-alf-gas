#pragma once
#include "../../tools/android/rust-perf/alf_perf.h"
#include <cmath>
#include <cstddef>
#include <cstdlib>

namespace AlfPacing {
inline AlfMoments Cpp(const double* samples, std::size_t count, double threshold) {
    AlfMoments result{};
    for (std::size_t i = 0; i < count; ++i) {
        const double value = samples[i];
        result.sum += value;
        result.squares += value * value;
        result.spikes += value > threshold;
    }
    return result;
}

// Called once per five-second stats window, never per draw or per flip.
inline AlfMoments Measure(const double* samples, std::size_t count, double threshold) {
#ifdef ALF_RUST_STATS
    static const bool enabled = [] {
        const char* opt = std::getenv("GOW3_RUST_STATS");
        return opt && opt[0] == '1' && opt[1] == 0;
    }();
    if (enabled) {
        const auto result = alf_moments(samples, count, threshold);
        if (result.spikes <= count && std::isfinite(result.sum) && std::isfinite(result.squares))
            return result;
    }
#endif
    return Cpp(samples, count, threshold);
}
}
