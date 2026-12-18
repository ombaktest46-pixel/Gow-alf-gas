#pragma once
#include <algorithm>
#include <cstdint>
#include <array>
#include <utility>

namespace alf81 {
using U = std::uint64_t;
constexpr U MiB = U{1} << 20;
struct Pressure {
    unsigned level{};
    unsigned update(U used, U soft, U high, U critical) {
        // Guard bands apply on the way down, without delaying escalation.
        auto above = [&](U threshold, unsigned tier) {
            return threshold && used >= threshold - (level >= tier ? threshold/25 : 0);
        };
        level = above(critical,3) ? 3 : above(high,2) ? 2 : above(soft,1) ? 1 : 0;
        return level;
    }
};
struct Depth {
    unsigned value = 4, healthy = 0;
    unsigned update(unsigned pressure, unsigned frame_us, unsigned target_us, U submit_us,
                    bool throughput=false) {
        const bool late = frame_us > target_us + target_us / 4;
        // In the optional throughput mode, do not automatically shrink the
        // submission window to four just because frames are late. Only allow
        // six when memory pressure is zero and submit latency is below 750us.
        // The manual cap, pressure drops, hysteresis and exact waits stay intact.
        const unsigned limit = pressure >= 3 ? 2 : pressure >= 2 || submit_us >= 2000 ? 3 :
                               submit_us >= 750 ? 4 :
                               late ? (throughput && pressure==0 && submit_us>0 ? 6 : 4) : 8;
        if (limit < value) { value = limit; healthy = 0; }
        else if (limit == value) healthy = 0;
        else if (++healthy >= 32) { ++value; healthy = 0; }
        return value;
    }
};
struct Sweep {
    unsigned left = 0;
    U bytes = 0;
    bool available() const { return left && bytes; }
    void spend(U size) {
        if (left) --left;
        bytes -= std::min(bytes,size);
    }
};
// Entries are admitted only by the scheduler's completed-tick callback.
// Fixed storage and no global handles across device sessions.
template<class T, unsigned N>
struct Retired {
    // Default-initialize each move-only handle directly (UniqueImage has an explicit ctor).
    std::array<T,N> entries;
    U bytes{};
    void clear() {
        for (auto& e : entries) e = T{};
        bytes = 0;
    }
    bool put(T& item, U cap, U tick, U completed) {
        if (tick>completed) return false;
        if (!item || !item.size_bytes || item.size_bytes > cap || bytes > cap-item.size_bytes)
            return false;
        for (auto& e : entries) if (!e) {
            bytes += item.size_bytes;
            e = std::move(item);
            return true;
        }
        return false;
    }
    template<class Match>
    bool take(T& out, Match match) {
        if (out || !bytes) return false;
        for (auto& e : entries) if (e && match(e)) {
            bytes -= e.size_bytes;
            out = std::move(e);
            return true;
        }
        return false;
    }
};
}
