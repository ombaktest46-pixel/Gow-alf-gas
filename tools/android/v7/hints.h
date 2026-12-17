#pragma once
#include <array>
#include <atomic>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <fcntl.h>
#include <unistd.h>

namespace alf70 {
// Hashes are scheduling hints only. A collision cannot supply shader code or a cache hit.
struct CombatHints {
    static constexpr unsigned slots=256;
    std::array<uint64_t,slots> prior{};
    std::array<std::atomic<uint64_t>,slots> observed{};
    std::atomic<bool> attack{false}, changed{false};
    const char* path=std::getenv("GOW3_ALF_HINTS");
    static unsigned index(uint64_t key) { return unsigned(key^(key>>32))%slots; }
    CombatHints() {
        if (!path) return;
        const int fd=open(path,O_RDONLY|O_CLOEXEC|O_NOFOLLOW);
        if (fd<0) return;
        if (read(fd,prior.data(),sizeof(prior))!=sizeof(prior)) prior.fill(0);
        close(fd);
        for (unsigned i=0;i<slots;i++) observed[i].store(prior[i],std::memory_order_relaxed);
    }
    void note(uint64_t key) {
        if (!path || !key || !attack.load(std::memory_order_relaxed)) return;
        auto& cell=observed[index(key)];
        if (cell.load(std::memory_order_relaxed)!=key) {
            cell.store(key,std::memory_order_relaxed);
            changed.store(true,std::memory_order_relaxed);
        }
    }
    bool match(uint64_t key) const { return key && prior[index(key)]==key; }
    void save() const {
        if (!path || !changed.load()) return;
        auto copy=prior;
        for (unsigned i=0;i<slots;i++) copy[i]=observed[i].load();
        std::string tmp=std::string(path)+".XXXXXX";
        int fd=mkstemp(tmp.data());
        if (fd<0) return;
        const bool complete=write(fd,copy.data(),sizeof(copy))==sizeof(copy);
        if (close(fd)!=0 || !complete || rename(tmp.c_str(),path)!=0) unlink(tmp.c_str());
    }
};
inline CombatHints hints;
}
