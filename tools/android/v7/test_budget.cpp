#include "budget.h"
#include <random>
#include <cassert>
#include <cstdio>
#include <chrono>
int main() {
    uint32_t samples[64]{};
    assert(!alf70::saturated(89,false) && alf70::saturated(90,false));
    assert(!alf70::saturated(71,true) && alf70::saturated(72,true));
    std::mt19937 rng(70);
    for (int n=0;n<12000;++n) {
        for (auto& x:samples) x=rng()%24000;
        unsigned target=n==0?0:n==1?UINT32_MAX:14000+rng()%6000;
        assert(alf70_budget(samples,target,n%9)==alf70::cpp_budget(samples,target,n%9));
    }
    for (int n=0;n<6;n++) {
        std::fill_n(samples,64,0u);
        auto fn=n%2?alf70_budget:alf70::cpp_budget;
        unsigned sum=0;
        auto start=std::chrono::steady_clock::now();
        for(unsigned i=0;i<1000000;i++) {
            samples[i%64]=i%25000;
            sum+=fn(samples,16667,i%7);
        }
        auto elapsed=std::chrono::steady_clock::now()-start;
        std::printf("%s %.2f ns/window checksum=%u\n",n%2?"rust":"cpp",
            std::chrono::duration<double,std::nano>(elapsed).count()/1e6,sum);
    }
}
