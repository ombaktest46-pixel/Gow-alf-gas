#pragma once
#include <array>
#include <atomic>
#include <charconv>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <mutex>
#include <string>
#include <string_view>

namespace alf51 {
// Hints affect ordering only. A hit still requires the full serialized key,
// matching shader profile and successful Vulkan creation.
class SlowKeys {
    using Key = std::uint64_t;
    static constexpr size_t capacity = 2048;
    static size_t slot(Key key) { return (key ^ (key >> 32)) % capacity; }
    using Table = std::array<Key, capacity>;
    Table prior{};
    std::array<std::atomic<Key>, capacity> next{};
    std::atomic<bool> dirty{};
    std::mutex writer;
    const std::string path;
    unsigned loaded{};
public:
    explicit SlowKeys(const char* file) : path(file ? file : "") {
        if (path.empty()) return;
        auto* f = std::fopen(path.c_str(), "rb");
        if (!f) return;
        const bool valid = std::fread(prior.data(), sizeof(Key), capacity, f) == capacity &&
                           std::fgetc(f) == EOF && !std::ferror(f);
        std::fclose(f);
        if (!valid) { prior.fill(0); return; }
        for (size_t i=0; i<capacity; ++i) {
            if (prior[i] && slot(prior[i]) == i) {
                next[i].store(prior[i], std::memory_order_relaxed);
                ++loaded;
            } else prior[i] = 0;
        }
    }
    bool active() const { return loaded != 0; }
    bool match(Key key) const { return key && prior[slot(key)] == key; }
    bool priority(std::string_view name) const {
        if (name.size()!=24 || !name.starts_with("g_0x") || !name.ends_with(".key")) return false;
        Key key{};
        auto end = name.data()+20;
        auto [p, ec] = std::from_chars(name.data()+4, end, key, 16);
        return ec == std::errc{} && p == end && match(key);
    }
    void note(Key key) {
        if (!path.empty() && key && next[slot(key)].exchange(key, std::memory_order_relaxed)!=key)
            dirty.store(true);
    }
    void save() {
        std::lock_guard lock(writer);
        if (!dirty.exchange(false)) return;
        const auto tmp = path + ".tmp";
        Table snapshot{};
        for (size_t i=0; i<capacity; ++i) snapshot[i]=next[i].load(std::memory_order_relaxed);
        if (auto* f = std::fopen(tmp.c_str(), "wb")) {
            const bool full=std::fwrite(snapshot.data(),sizeof(Key),capacity,f)==capacity;
            if (std::fclose(f)==0 && full && std::rename(tmp.c_str(),path.c_str())==0) return;
            std::remove(tmp.c_str());
        }
        dirty.store(true);
    }
};
inline SlowKeys& costs() {
    static SlowKeys instance(std::getenv("ALF51_COST_PATH"));
    return instance;
}
}
