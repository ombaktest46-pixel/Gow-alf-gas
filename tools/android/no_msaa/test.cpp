#include "no_msaa.h"
#include <cassert>
static void checkWarmSlots();
static void checkExp3();
int main(int argc,char** argv) {
    assert(argc==2);
    checkWarmSlots();
    checkExp3();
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

constexpr unsigned char paired[] = {5,0,6,4};
static_assert(ultra4::common(1,paired,4)==5);
static_assert(ultra4::common(3,paired,4)==0);
static_assert(ultra4::common(4,paired,4)==6);
static_assert(ultra4::common(12,paired,4)==4);
static_assert(ultra4::common(16,paired,4)==0);
static_assert(ultra4::common(0,paired,4)==0);
static_assert(!ultra4::permits(6,0,5.9f) && ultra4::permits(5,0,5));
static_assert(!ultra4::permits(5,5,6));
static_assert([] {
    struct Info {
        unsigned guest_address=42, stencil_addr=42, pitch=640, size=640*360, num_samples=2;
        struct {unsigned levels=1,layers=1;} resources;
        struct {bool has_stencil=true;} props;
    } color,depth;
    if (!alfms::stencilLayout(color,depth)) return false;
    color.pitch=768;
    if (alfms::stencilLayout(color,depth)) return false;
    color.pitch=640;
    color.num_samples=1;
    if (alfms::stencilLayout(color,depth)) return false;
    color.num_samples=2;
    depth.stencil_addr++;
    return !alfms::stencilLayout(color,depth);
}());
