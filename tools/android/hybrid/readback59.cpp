#include "video_core/texture_cache/readback_queue.h"
#include <chrono>
#include <cstdio>
#include <random>

int main() {
    VideoCore::ReadbackQueue<int> q;
    std::mt19937 rng(59);
    for (unsigned i=0; i<64; ++i) q.Push(4096*i, 128, 1+i/4, i);
    q.Cancel(4096*8, 1, [](auto&){}, true);
    for (int run=0; run<3; ++run) {
        auto start = std::chrono::steady_clock::now();
        unsigned long long sum=0;
        for (unsigned i=0; i<200000; ++i) {
            unsigned page=rng()%64, offset=rng()%256;
            bool exact=i%2;
            auto tick=q.RequiredTick(4096*page+offset,1,exact);
            assert(tick == (page==8 || (exact && offset>=128) ? 0 : 1+page/4));
            sum+=tick;
        }
        auto ns=std::chrono::duration_cast<std::chrono::nanoseconds>(
            std::chrono::steady_clock::now()-start).count();
        std::printf("%.2f ns/lookup checksum=%llu\n", ns/200000., sum);
    }
    assert(q.RequiredTick(0,64*4096,true)==16);
    assert(q.RequiredTick(0,0)==0);
    int retired=0;
    q.Retire([](auto tick){return tick<=3;},[&](auto& entry){assert(entry.payload==retired++);});
    assert(retired==12 && q.Bytes()==52*128);
}
