#include "wait_stats.h"
#include <cassert>
#include <random>
int main() {
    uint32_t data[256]{};
    std::mt19937 rng(58);
    for (int n = 0; n < 1000; ++n) {
        uint64_t peak = 0, slow = 0;
        for (auto& v : data) {
            v = n == 0 ? 0 : n == 1 ? UINT32_MAX : rng() % 2000;
            peak = std::max<uint64_t>(peak, v);
            slow += v >= 1000;
        }
        auto expected = (peak << 32) | slow;
        assert(alf58::cpp_stats(data) == expected);
        assert(alf_wait_stats(data) == expected);
    }
    for (int i = 0; i < 6; ++i) {
        auto fn = i % 2 ? alf_wait_stats : alf58::cpp_stats;
        uint64_t sum = 0;
        auto start = std::chrono::steady_clock::now();
        for (unsigned j = 0; j < 500000; ++j) {
            data[0] = j;
            sum += fn(data);
        }
        auto elapsed = std::chrono::steady_clock::now() - start;
        std::printf("%s %.2f ns/batch checksum=%llu\n", i % 2 ? "Rust" : "C++",
            std::chrono::duration<double,std::nano>(elapsed).count()/500000,
            (unsigned long long)sum);
    }
}
