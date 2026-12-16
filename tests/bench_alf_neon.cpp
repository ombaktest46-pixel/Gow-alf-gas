#include <arm_neon.h>
#include "alf_pacing.h"
AlfMoments Neon(const double* x, size_t n, double threshold) {
    auto a=vdupq_n_f64(0), b=a;
    auto spikes=vdupq_n_u64(0);
    const auto limit=vdupq_n_f64(threshold);
    size_t i=0;
    for (;i+1<n;i+=2) {
        const auto v=vld1q_f64(x+i);
        a=vaddq_f64(a,v);
        b=vfmaq_f64(b,v,v);
        spikes=vsubq_u64(spikes,vcgtq_f64(v,limit));
    }
    auto out=AlfPacing::Cpp(x+i,n-i,threshold);
    out.sum+=vaddvq_f64(a);
    out.squares+=vaddvq_f64(b);
    out.spikes+=vaddvq_u64(spikes);
    return out;
}
#include "alf_pacing.h"
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdio>
#include <random>

using Samples = std::array<double, 300>;

static void check(const Samples& data, size_t n) {
    const auto a = AlfPacing::Cpp(data.data(), n, 25);
    const auto b = Neon(data.data(), n, 25);
    assert(a.spikes == b.spikes && std::abs(a.sum-b.sum) < 1e-9);
    assert(std::abs(a.squares - b.squares) <= 1e-12 * (1 + a.squares));
}

template<class F>
static void bench(const char* name, Samples data, F fn) {
    using Clock = std::chrono::steady_clock;
    constexpr int repeats = 20000;
    double checksum = 0;
    const auto start = Clock::now();
    for (int i = 0; i < repeats; ++i) {
        data[0] = i % 50;
        auto r = fn(data.data(), data.size(), 25);
        checksum += r.sum + r.squares + r.spikes;
    }
    const double ns = std::chrono::duration<double, std::nano>(Clock::now() - start).count();
    std::printf("%s %.1f ns/window checksum %.0f\n", name, ns / repeats, checksum);
}

int main() {
    Samples data{};
    std::mt19937 random(870);
    for (auto& x : data) x = 10.0 + random() % 321 / 10.0;
    data[1] = 25;
    std::sort(data.begin(), data.end());
    for (size_t n = 0; n <= data.size(); ++n) check(data, n);
    for (int i = 0; i < 5; ++i) {
        bench("C++", data, AlfPacing::Cpp);
        bench("NEON", data, Neon);
    }
}
