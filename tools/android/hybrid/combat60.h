#pragma once
#include <atomic>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <fcntl.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>
#include "wait_stats.h"

namespace combat60 {
struct Counters {
    std::atomic<unsigned> switches{}, draws{}, blended{}, msaa{}, submits{}, waits{};
};
inline Counters counters;
inline const uint32_t* connect() {
    const char* path = std::getenv("GOW3_ALF_ATTACK_FILE");
    if (!path) return nullptr;
    int fd = open(path, O_RDONLY | O_CLOEXEC | O_NOFOLLOW);
    if (fd < 0) return nullptr;
    struct stat st{};
    auto ptr = fstat(fd,&st)==0 && st.st_size==4 ?
        mmap(nullptr,4,PROT_READ,MAP_SHARED,fd,0) : MAP_FAILED;
    close(fd);
    if (ptr == MAP_FAILED) return nullptr;
    std::fprintf(stderr,"ALF60 attack profiling active\n");
    return static_cast<const uint32_t*>(ptr);
}
inline const uint32_t* const input = connect();
inline void draw(bool blend, unsigned samples, uint64_t shader) {
    if (!input) return;
    counters.draws.fetch_add(1,std::memory_order_relaxed);
    if (blend) {
        static thread_local uint64_t previous=0;
        if (previous!=shader) counters.switches.fetch_add(1,std::memory_order_relaxed);
        previous=shader;
        counters.blended.fetch_add(1,std::memory_order_relaxed);
        if (samples>1) counters.msaa.fetch_add(1,std::memory_order_relaxed);
    }
}
struct Frame {
    uint32_t us, draws, blend, msaa, submit, wait, switches;
};
struct Window {
    static constexpr unsigned N=12;
    Frame ring[N]{};
    unsigned cursor=0, valid=0, left=0, sequence=0, lastEvent=0;
    void report(const char* phase) const {
        uint32_t times[256]{};
        uint64_t total=0, draw=0, blend=0, msaa=0, submit=0, wait=0;
        unsigned missed=0, switches=0;
        for (unsigned i=0;i<valid;i++) {
            const auto& f=ring[i];
            times[i]=f.us; switches+=f.switches;
            total+=f.us; missed+=f.us>16667;
            draw+=f.draws; blend+=f.blend; msaa+=f.msaa; submit+=f.submit; wait+=f.wait;
        }
#ifdef ALF_RUST
        const auto peak=alf_wait_stats(times)>>32;
#else
        const auto peak=alf58::cpp_stats(times)>>32;
#endif
        std::fprintf(stderr,"ALF60 id=%u phase=%s frames=%u total_us=%llu peak_us=%u over16=%u blend_ps_changes=%u draws=%llu blend=%llu blend_msaa=%llu submits=%llu readback_us=%llu\n",
            sequence,phase,valid,(unsigned long long)total,unsigned(peak),missed,switches,
            (unsigned long long)draw,(unsigned long long)blend,(unsigned long long)msaa,
            (unsigned long long)submit,(unsigned long long)wait);
    }
    void push(Frame frame, unsigned event) {
        if (event!=lastEvent) {
            lastEvent=event;
            if (!left) {
                sequence=event;
                if (valid) report("before");
                left=2*N;
            }
        }
        ring[cursor]=frame;
        cursor=(cursor+1)%N;
        if (valid<N) ++valid;
        if (left) {
            --left;
            if (left==N) report("attack");
            if (!left) report("after");
        }
    }
};
inline void frame() {
    if (!input) return;
    using namespace std::chrono;
    static Window window;
    static auto previous=steady_clock::now();
    static bool primed=false;
    const auto now=steady_clock::now();
    const auto dt=duration_cast<microseconds>(now-previous).count();
    previous=now;
    Frame f{uint32_t(std::min<int64_t>(dt,UINT32_MAX)),
        counters.draws.exchange(0), counters.blended.exchange(0), counters.msaa.exchange(0),
        counters.submits.exchange(0), counters.waits.exchange(0), counters.switches.exchange(0)};
    const auto event=__atomic_load_n(input,__ATOMIC_ACQUIRE);
    if (primed) window.push(f,event);
    else { window.lastEvent=event; primed=true; }
}
}
