#pragma once
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <memory>
#include <mutex>
#include <span>
#include <utility>

namespace alf83 {
using Word = std::uint32_t;
using View = std::span<const Word>;
constexpr bool fits(size_t offset, size_t n, size_t limit) {
    return offset <= limit && n <= limit-offset;
}
// Preserve the guest's zero-body NOP (encoded count 0x3fff) and type-2 padding.
constexpr Word words(Word h) {
    return (h>>30)==2 ? 1 : 1+(((h>>16)+1)&0x3fff);
}
constexpr Word minimum(Word opcode) {
    switch (opcode) {
    case 0x10: return 0;
    case 0x16: case 0x20: case 0x26: case 0x2d: case 0x39: return 2;
    case 0x11: case 0x22: case 0x33: case 0x37: case 0x3f: return 3;
    case 0x15: case 0x24: case 0x25: case 0x35: case 0x48: case 0x83: return 4;
    case 0x27: case 0x47: return 5;
    case 0x2c: case 0x38: case 0x3c: case 0x49: case 0x50: return 6;
    case 0x9d: return 9;
    default: return 1;
    }
}
constexpr bool valid(Word h, size_t remaining) {
    if ((h>>30)==2) return remaining!=0;
    return (h>>30)==3 && words(h)<=remaining && words(h)>minimum((h>>8)&255);
}
[[noreturn]] inline void fault(const char* stage, Word h, size_t left, size_t offset) {
    std::fprintf(stderr,"ALF83_PM4 stage=%s header=%08x words=%u remaining=%zu offset=%zu exit=23\n",
                 stage,h,words(h),left,offset);
    std::fflush(stderr);
    std::_Exit(23);
}
// Returns words consumed from this fragment, never from a subsequent submission.
inline size_t append(std::span<Word> scratch, size_t held, View input, size_t total) {
    if (held>total || total>scratch.size()) return 0;
    const auto n=std::min(total-held,input.size());
    if (n) std::memcpy(scratch.data()+held,input.data(),n*sizeof(Word));
    return n;
}

// Each coroutine owns one contiguous DCB/CCB lease until its handle is destroyed.
// Only idle storage is cached, with an 8 MiB ceiling. No clearing before memcpy.
class Commands {
    struct Block { std::unique_ptr<Word[]> data; size_t capacity{}; };
    std::mutex mutex;
    std::array<Block,4> idle{};
    void release(Block block) {
        if (block.capacity>524288) return;
        std::scoped_lock lock(mutex);
        for (auto& slot:idle) if (!slot.data) { slot=std::move(block); return; }
    }
public:
    struct Lease {
        Commands* owner{};
        Block block{};
        Lease()=default;
        Lease(Lease&&)=default;
        ~Lease() { if (block.data) owner->release(std::move(block)); }
    };
    Lease copy(View& draw, View& constant) {
        Lease lease;
        const size_t count=draw.size()+constant.size();
        if (!count) return lease;
        lease.owner=this;
        auto& b=lease.block;
        {
            std::scoped_lock lock(mutex);
            for (auto& slot:idle) if (slot.data && slot.capacity>=count) {
                b=std::move(slot);
                break;
            }
        }
        if (!b.data) {
            b.capacity=(count+1023)&~size_t(1023);
            b.data.reset(new Word[b.capacity]);
        }
        auto* p=b.data.get();
        for (auto* v:{&draw,&constant}) {
            if (v->empty()) continue;
            std::memcpy(p,v->data(),v->size_bytes());
            *v=View(p,v->size());
            p+=v->size();
        }
        return lease;
    }
};
}
