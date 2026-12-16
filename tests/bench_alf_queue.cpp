#include "video_core/renderer_vulkan/vk_async_compiler.h"
#include <cassert>
#include <cstdio>

int main() {
    using Clock = std::chrono::steady_clock;
    for (int trial = 0; trial < 5; ++trial) {
        Vulkan::AsyncCompiler queue(2, 64);
        std::atomic<unsigned> done{};
        const auto start = Clock::now();
        constexpr unsigned count = 20000;
        for (unsigned i = 0; i < count; ++i) {
            while (!queue.Submit([&] { done.fetch_add(1, std::memory_order_relaxed); }, i % 8 == 0))
                std::this_thread::yield();
        }
        queue.Stop();
        assert(done == count);
        std::printf("queue %.1f ns/job\n",
            std::chrono::duration<double, std::nano>(Clock::now() - start).count() / count);
    }
}
