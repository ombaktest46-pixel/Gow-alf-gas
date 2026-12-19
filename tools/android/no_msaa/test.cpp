#include "cost51.h"
static void checkCosts();
#include "no_msaa.h"
#include <cassert>
static void checkWarmSlots();
static void checkExp3();
int main(int argc,char** argv) {
    assert(argc==2);
    checkWarmSlots();
    checkExp3();
    checkCosts();
    const unsigned mode=unsigned(std::atoi(argv[1]));
    assert(alfms::mode()==mode);
    for(unsigned n:{1u,2u,4u,8u}) {
        const unsigned host=alfms::effective(n);
        assert(host==(n==2 && mode==2 ? 1:n));
        assert(alfms::effective(host)==host);
        alfms::stats.pass(n,host,host,host,host,false,n);
    }
    assert(alfms::stats.converted==unsigned(mode==2));
    assert(alfms::stats.multi==(mode==2?2:3));
    alfms::stats.report();
    assert(!alfms::stats.converted && !alfms::stats.multi);
}

#include "warm_slot.h"
#include <future>
#include <thread>

static void checkWarmSlots() {
    using Slot = alfms::WarmSlot<int>;
    Slot queued;
    assert(!queued.take());
    queued.build([] { assert(false); return std::make_unique<int>(0); });
    assert(!queued.take());

    Slot running;
    std::promise<void> started, release;
    std::thread worker([&] {
        running.build([&] {
            started.set_value();
            release.get_future().wait();
            return std::make_unique<int>(42);
        });
    });
    started.get_future().wait();
    auto draw = std::async(std::launch::async, [&] { return running.take(); });
    release.set_value();
    auto pipeline = draw.get();
    worker.join();
    assert(pipeline && *pipeline == 42 && !running.take());

    Slot duplicate;
    std::atomic<unsigned> calls{};
    auto job = [&] { duplicate.build([&] { ++calls; return std::make_unique<int>(7); }); };
    std::thread other(job);
    job();
    other.join();
    assert(calls == 1 && *duplicate.take() == 7);
    Slot failed;
    try { failed.build([]() -> std::unique_ptr<int> { throw 1; }); } catch (int) {}
    assert(!failed.take());
}

#include "exp3.h"
static void checkExp3() {
    struct Timeline {
        unsigned done{}, waits{};
        bool IsFree(unsigned tick) const {return tick<=done;}
        void Wait(unsigned tick) {assert(!IsFree(tick));done=tick;++waits;}
    } a,b;
    alfms::PresentUse<Timeline> slot;
    slot.retire();
    slot.submitted(&a,7);
    b.done=90;
    slot.retire();
    slot.retire();
    assert(a.done==7 && a.waits==1);
    slot.submitted(&b,88);
    slot.retire();
    assert(b.waits==0);
    static_assert(alfms::layers(2,4,4)==2 && alfms::layers(4,4,4)==0);
    static_assert(alfms::mip(360,2)==90 && alfms::mip(1,31)==1);
    static_assert(!alfms::overlaps(2,4,2) && alfms::overlaps(4,2,3));
    for(unsigned src=0;src<5;src++) for(unsigned dst=0;dst<5;dst++) {
        unsigned data[]={0,1,2,3,4,5,6,7};
        for(unsigned i=0;i<4;++i) {
            auto k=alfms::copyIndex(src,dst,4,i);
            data[dst+k]=data[src+k];
        }
        for(unsigned i=0;i<4;++i) assert(data[dst+i]==src+i);
    }
}

#include "ultra.h"
static_assert(ultra4::level(1024,1024,10)==4);
static_assert(ultra4::level(2048,2048,11)==5);
static_assert(ultra4::level(4096,4096,12)==6);
static_assert(ultra4::level(8192,8192,14)==6);
static_assert(ultra4::level(1024,512,10)==3);
static_assert(ultra4::level(2048,2048,1)==0);
static_assert(ultra4::level(2048,2048,4)==0);
static_assert(ultra4::level(2048,128,9)==0);
static_assert(ultra4::level(256,256,8)==0);
static_assert(ultra4::level(512,512,10,true)==5);
static_assert(ultra4::level(1024,1024,10,true)==6);
static_assert(ultra4::level(2048,2048,11,true)==7);
static_assert(ultra4::level(4096,4096,12,true)==7);
static_assert(ultra4::level(2048,1024,6,true)==5);
static_assert(ultra4::level(2048,2048,4,true)==0);
static_assert(ultra4::level(128,128,8,true)==3);
static_assert(ultra4::level(256,256,8,true)==4);
static_assert(ultra4::level(64,64,7,true)==0);
static_assert(ultra4::level(128,128,1,true)==0);
static_assert(ultra4::level(256,32,8,true)==0);

static void checkCosts() {
    const char* file = std::getenv("TEST_SLOW_KEYS");
    assert(file);
    std::remove(file);
    constexpr auto key = 0x123456789abcdef0ULL;
    alf51::SlowKeys first(file);
    assert(!first.active());
    std::thread a([&]{ first.note(key); });
    std::thread b([&]{ first.note(42); });
    a.join();
    b.join();
    first.save();
    assert(!first.active());
    alf51::SlowKeys reload(file);
    assert(reload.match(key) && reload.match(42));
    assert(reload.priority("g_0x123456789abcdef0.key"));
    assert(!reload.priority("g_0x123456789abcdef1.key"));
    assert(!reload.priority("c_0x123456789abcdef0.key"));
    assert(!reload.priority("g_0x123456789abcdef0.key.tmp"));
    assert(!reload.priority("g_0x123456789abcdezz.key"));
    auto* f = std::fopen(file, "wb");
    assert(f);
    std::fputs("truncated", f);
    std::fclose(f);
    assert(!alf51::SlowKeys(file).active());
    std::remove(file);
}

static_assert(ultra4::requested(0)==0 && ultra4::requested(1)==2 && ultra4::requested(2)==4 && ultra4::requested(3)==5 && ultra4::requested(4)==7);

#include "upload57.h"
static_assert(alf57::wave(0,64,0)==32);
static_assert(alf57::wave(0,32,2)==16);
static_assert(alf57::wave(0,32,3)==8);
static_assert(alf57::wave(16,32,3)==16);
static_assert(!alf57::drain(0,64,16) && alf57::drain(16,1,16));
static_assert(!alf57::drain(8,8,16) && alf57::drain(8,9,16));
static_assert(alf57::narrowBlock(false,false,false,1,64,4096,8192,16384));
static_assert(!alf57::narrowBlock(true,false,false,1,64,4096,8192,16384));
static_assert(!alf57::narrowBlock(false,false,false,1,128,1,8192,16384));
static_assert(!alf57::narrowBlock(false,false,false,2,128,4096,8192,16384));

#include "queue60.h"
static_assert(alf60stable::queue(2,1,3,true)==2);
static_assert(alf60stable::queue(3,1,3,true)==3);
static_assert(alf60stable::queue(3,2,2,false)==2);
static_assert(alf60stable::queue(0,3,3,true)==1);
static_assert(alf60stable::queue(0,3,2,false)==2);
static_assert(alf60stable::queue(2,0,0,false)==1);

#include "residency61.h"
static_assert(alf61::soft(1000)==780 && alf61::pressure(1000)==890);
static_assert(alf61::limitWrites(2,800,1000));
static_assert(!alf61::limitWrites(3,800,1000));
static_assert(!alf61::limitWrites(2,875,1000));
static_assert(!alf61::limitWrites(0,0,0));
static_assert(alf61::canWrite(true,0) && !alf61::canWrite(true,1));
static_assert(alf61::canWrite(false,10));
