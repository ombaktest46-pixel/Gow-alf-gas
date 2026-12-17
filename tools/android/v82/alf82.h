#pragma once
#include "alf81.h"
#include <thread>
#include <array>
#include <algorithm>

namespace alf82 {
using namespace std::chrono;
using U=alf81::U;
using L=unsigned long long;
using alf81::Counter;
inline unsigned setting(const char* key,unsigned fallback,unsigned lo,unsigned hi) {
    const auto* s=std::getenv(key);
    if (!s || !*s) return fallback;
    char* end=nullptr;
    const auto n=std::strtoul(s,&end,10);
    return !*end && n>=lo && n<=hi ? unsigned(n) : fallback;
}
struct Options {
    unsigned limit=setting("ALF82_LIMIT",60,0,60);
    unsigned minfps=setting("ALF82_MIN",35,20,60);
    unsigned maxfps=setting("ALF82_MAX",60,20,60);
    unsigned mode=setting("ALF82_MODE",1,0,3);
    unsigned upload=setting("ALF82_UPLOAD",0,0,128);
    unsigned cache=setting("ALF82_POOL",24,0,64);
    unsigned thermal=setting("ALF82_THERMAL",99,0,6);
    bool pacing=setting("ALF82_PACING",1,0,1);
    bool dynamic=setting("ALF82_DYNAMIC",0,0,1);
    bool smoothing=setting("ALF82_SMOOTH",1,0,1);
    bool relief=setting("ALF82_RELIEF",0,0,1);
    bool low=setting("ALF82_LOW",0,0,1);
};
inline const Options& options() { static const Options o; return o; }
inline Counter gpuUs{},fenceUs{},uploadBytes{},poolReject{},waves{},windowId{},drawTick{},drawDone{};
inline std::atomic<unsigned> budgetMB{32}, warm{32}, effectiveFps{60};
inline U poolCap(U pressure,U usage,U budget) {
    const auto& o=options();
    if (!o.cache || (budget && usage>=budget-budget/16)) return 0;
    // Pressure is relative to a discounted budget. Keep a bounded working set
    // until actual heap headroom also disappears.
    const unsigned mb=pressure>=3 ? 8 : pressure==2 ? 16 : 64;
    return std::min(mb,o.cache)*alf81::MiB;
}
struct Window {
    unsigned p50,p95,p99,cpu,gpu,period,pressure,peak,mode,thermal,cap,uploaded;
};
static_assert(sizeof(Window)==48);
#ifdef ALF_RUST
extern "C" unsigned alf82_policy(Window);
#endif
inline unsigned decide(Window w) {
#ifdef ALF_RUST
    return alf82_policy(w);
#else
    const bool hot=w.pressure>=3 || w.p95>w.period*5/4;
    return (hot?1u:2u) | ((hot?8u:32u)<<8) | ((hot?4u:12u)<<16) | (unsigned(hot)<<24);
#endif
}
struct Adaptive {
    unsigned frames=2, fps=60, up=0, down=0;
    void update(unsigned decision,const Options& o) {
        const auto state=decision>>24;
        down=state==1?down+1:0;
        up=state==2?up+1:0;
        const unsigned desired=std::clamp(decision&255u,1u,3u);
        if (desired<frames || (desired>frames && up>=3)) frames=desired;
        if (!o.limit || !o.dynamic) return;
        const auto high=std::min(o.limit,o.maxfps),low=std::min(high,o.minfps);
        if (down>=(o.mode==3?1u:2u)) { fps-=std::min(5u,fps); down=0; }
        if (up>=3) { fps+=5; up=0; }
        fps=std::clamp(fps,low,high);
    }
};
struct Pacer {
    using Clock=steady_clock;
    Clock::time_point deadline{};
    unsigned last=0;
    Clock::time_point next(Clock::time_point now,unsigned fps,bool smooth) {
        if (fps<20 || fps>60) { last=0; return now; }
        auto step=nanoseconds(1000000000ULL/fps);
        if (last!=fps || now>deadline+step/2) deadline=now;
        last=fps;
        auto due=std::max(deadline,now);
        deadline=(smooth?deadline:due)+step;
        return due;
    }
};
template<class Queue,class Wait>
unsigned retire(Queue& ticks,U ready,U done,unsigned limit,Wait wait) {
    while (!ticks.empty() && ticks.front()<=done) ticks.pop_front();
    ticks.push_back(ready);
    const auto pending=unsigned(ticks.size());
    // The flip has already been submitted. Before returning to guest work,
    // leave at most (limit - 1) older frames on this draw timeline.
    if (pending>=limit) {
        const auto tick=ticks[pending-limit];
        if (tick>done) wait(tick);
        while (!ticks.empty() && ticks.front()<=tick) ticks.pop_front();
    }
    return pending;
}
inline unsigned capPercent(int cpu) {
    if (cpu<0 || cpu>=8) return 0;
    auto read=[cpu](const char* name){
        char path[150];
        std::snprintf(path,sizeof(path),"/sys/devices/system/cpu/cpu%d/cpufreq/%s",cpu,name);
        auto* f=std::fopen(path,"r");
        if (!f) return 0u;
        unsigned hz=0;
        if (std::fscanf(f,"%u",&hz)!=1) hz=0;
        std::fclose(f);
        return hz;
    };
    const auto hw=read("cpuinfo_max_freq"), cap=read("scaling_max_freq");
    return hw ? unsigned(U(cap)*100/hw) : 0;
}
struct Controller {
    Pacer pacer;
    Adaptive policy;
    std::array<unsigned,64> samples{};
    unsigned count=0,peak=0;
    U last=0,prevCpu=0,blocked=0,slept=0;
    Controller() {
        const auto& o=options();
        policy.fps=o.dynamic ? std::min(o.limit,o.maxfps) : o.limit;
    }
    template<class Queue,class Scheduler>
    void flip(Queue& ticks,Scheduler& scheduler,U ready,unsigned requested,unsigned capacity) {
        const auto& o=options();
        unsigned limit=std::min(requested?requested:policy.frames,std::max(1u,capacity));
        if(o.low) limit=1;
        auto start=alf81::us();
        const auto known=scheduler.AlfCompleted();
        const auto inFlight=retire(ticks,ready,known,limit,[&](U tick){
            scheduler.Wait(tick);
            blocked+=alf81::us()-start;
        });
        drawTick.store(ready);
        drawDone.store(scheduler.AlfCompleted());
        peak=std::max(peak,inFlight);
        const unsigned fps=policy.fps;
        effectiveFps.store(fps?fps:60);
        // 60 Hz remains the game's own clock. Lower caps throttle real flips only.
        if (fps && (fps<60 || o.pacing)) {
            const auto now=steady_clock::now();
            const auto due=pacer.next(now,fps,o.pacing && o.smoothing);
            if (now<due) {
                std::this_thread::sleep_until(due);
                slept+=duration_cast<microseconds>(steady_clock::now()-now).count();
            }
        }
        const U now=alf81::us();
        const U prev=std::exchange(last,now);
        if (!prev) return;
        samples[count++]=unsigned(std::min<U>(now-prev,UINT32_MAX));
        if (count!=samples.size()) return;
        count=0;
        std::sort(samples.begin(),samples.end());
        timespec ts{};
        clock_gettime(CLOCK_THREAD_CPUTIME_ID,&ts);
        U cpu=U(ts.tv_sec)*1000000+ts.tv_nsec/1000;
        unsigned cpuAvg=prevCpu && cpu>prevCpu ? unsigned((cpu-prevCpu)/64) : 0;
        prevCpu=cpu;
        const U uploaded=uploadBytes.exchange(0);
        const auto gpu=unsigned(gpuUs.exchange(0));
        const auto core=sched_getcpu();
        const auto cap=capPercent(core);
        Window w{samples[31],samples[60],samples[63],cpuAvg,gpu,1000000/(fps?fps:60),
            unsigned(alf81::pressure.load()),peak,o.mode,o.thermal,cap,unsigned(uploaded/alf81::MiB)};
        const unsigned action=decide(w);
        policy.update(action,o);
        budgetMB.store(o.upload?o.upload:o.mode?((action>>8)&255):32);
        warm.store(o.mode?((action>>16)&255):32);
        ++windowId;
        if (alf81::enabled()) {
            U sum=0; for(auto t:samples) sum+=t;
            std::fprintf(stderr,"ALF82_QUEUE requested=%u effective=%u pending_before_wait=%u peak=%u ready=%llu known=%llu wait_us=%llu fence_us=%llu capacity=%u\n",
                requested,limit,inFlight,peak,L(ready),L(known),L(blocked),L(fenceUs.exchange(0)),capacity);
            std::fprintf(stderr,"ALF82_FRAME_PACING fps=%.2f target=%u p50_us=%u p95_us=%u p99_us=%u sleep_us=%llu frames=64\n",
                sum?64000000.0/sum:0.0,fps,w.p50,w.p95,w.p99,L(slept));
            std::fprintf(stderr,"ALF82_CPU core=%d cap_pct_or_na=%d thread_us_or_na=%d thermal_at_launch=%d\n",
                core,cap?int(cap):-1,cpuAvg?int(cpuAvg):-1,o.thermal==99?-1:int(o.thermal));
            std::fprintf(stderr,"ALF82_TEXTURE_POOL retained=%llu rejected=%llu upload_bytes=%llu wave_mb=%u drains=%llu\n",
                L(alf81::poolBytes.load()),L(poolReject.exchange(0)),L(uploaded),budgetMB.load(),L(waves.exchange(0)));
            std::fprintf(stderr,"ALF82_MEMORY_PRESSURE level=%u used=%llu budget=%llu\n",w.pressure,L(alf81::used.load()),L(alf81::budget.load()));
        }
        peak=0; blocked=slept=0;
    }
};
}
