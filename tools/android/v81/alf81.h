#pragma once
#include "policy81.h"
#include <chrono>
#include <atomic>
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <sched.h>

namespace alf81 {
inline bool enabled() {
    static const bool yes = [] {
        auto p = std::getenv("GOW3_ALF81_TRACE");
        return p && *p=='1';
    }();
    return yes;
}
inline U us() {
    using namespace std::chrono;
    return duration_cast<microseconds>(steady_clock::now().time_since_epoch()).count();
}
using Counter = std::atomic<U>;
inline Counter used{}, budget{}, submitted{}, completed{}, depth{}, pressure{}, frameUs{}, targetUs{16667};
inline Counter hits{}, misses{}, evicted{}, created{}, reused{}, upload{}, staging{}, waits{}, waitUs{},
               submitUs{}, submits{}, peakSubmit{}, backingSkips{}, merged{}, poolBytes{};
inline std::atomic<bool> failed{};
inline void add(Counter& v, U n=1) {
    if (enabled()) v.fetch_add(n,std::memory_order_relaxed);
}
[[noreturn]] inline void stop(const char* where, int result, U tick, U known=0) {
    // No unwinding: destructors may submit, block on an unsignalled tick or touch a lost device.
    // Only the isolated game process exits. Preserve the first failure across racing reporters.
    if (!failed.exchange(true)) {
        std::fprintf(stderr,"ALF81 fatal=%s result=%d tick=%llu known=%llu submitted=%llu completed=%llu depth=%llu heap_used=%llu budget=%llu pooled=%llu pressure=%llu submit_peak_us=%llu core=%d\n",
            where,result,(unsigned long long)tick,(unsigned long long)known,
            (unsigned long long)submitted.load(),(unsigned long long)completed.load(),
            (unsigned long long)depth.load(),(unsigned long long)used.load(),
            (unsigned long long)budget.load(),(unsigned long long)poolBytes.load(),
            (unsigned long long)pressure.load(),(unsigned long long)peakSubmit.load(),sched_getcpu());
        std::fflush(stderr);
        std::_Exit(result == -4 ? 74 : 75);
    }
    for (;;) sched_yield();
}
inline void guard() {
    if (failed.load(std::memory_order_acquire)) stop("latched",-4,0);
}
inline void publish(Counter& counter, U v) {
    U old=counter.load(std::memory_order_relaxed);
    while (old<v && !counter.compare_exchange_weak(old,v,std::memory_order_relaxed)) {}
}
inline void report(const std::uint32_t* sorted) {
    if (!enabled()) return;
    using L = unsigned long long;
    auto read=[](Counter& v)->L { return v.exchange(0,std::memory_order_relaxed); };
    timespec ts{};
    static thread_local U prev{};
    const bool valid = clock_gettime(CLOCK_THREAD_CPUTIME_ID,&ts)==0;
    const U cpu=U(ts.tv_sec)*1000000+ts.tv_nsec/1000;
    const long long cpu_avg=valid && prev && cpu>=prev ? static_cast<long long>((cpu-prev)/64) : -1;
    prev=valid ? cpu : 0;
    std::fprintf(stderr,"ALF81 frames=64 core=%d gpucomm_cpu_us_avg=%lld wall_p50_us=%u p95_us=%u p99_us=%u max_us=%u heap_used=%llu budget=%llu pressure=%llu depth=%llu pool_bytes=%llu hits=%llu misses=%llu evictions=%llu alloc=%llu reuse=%llu upload_mip_bytes=%llu staging_bytes=%llu submits=%llu submit_us_total=%llu submit_us_max=%llu waits=%llu wait_us_total=%llu backing_skips=%llu merged_barriers=%llu\n",
        sched_getcpu(),cpu_avg,sorted[31],sorted[60],sorted[63],sorted[63],L(used.load()),L(budget.load()),
        L(pressure.load()),L(depth.load()),L(poolBytes.load()),read(hits),read(misses),read(evicted),
        read(created),read(reused),read(upload),read(staging),read(submits),read(submitUs),read(peakSubmit),
        read(waits),read(waitUs),read(backingSkips),read(merged));
}
}
