#pragma once
#include <memory>
#include <mutex>

namespace alfms {
// One exact pipeline key. No global cache or program lock while compiling.
// A foreground miss takes over queued work, or joins just this running build.
template<class Pipeline>
class WarmSlot {
    std::mutex mutex;
    std::unique_ptr<Pipeline> result;
    bool claimed = false;
public:
    template<class Build>
    void build(Build make) {
        std::lock_guard lock(mutex);
        if (claimed) return;
        claimed = true;
        result = make();
    }
    std::unique_ptr<Pipeline> take() {
        std::lock_guard lock(mutex);
        claimed = true;
        return std::move(result);
    }
};
}
