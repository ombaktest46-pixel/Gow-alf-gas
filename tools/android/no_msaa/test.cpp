#include "no_msaa.h"
#include <cassert>
static void checkWarmSlots();
int main(int argc,char** argv) {
    assert(argc==2);
    checkWarmSlots();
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
