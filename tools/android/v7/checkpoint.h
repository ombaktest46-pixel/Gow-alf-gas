#pragma once
#include <cstddef>
#include <vector>

namespace alf80 {
// Read into scratch and commit only a complete, bounded Vulkan snapshot.
// An incomplete call reports bytes written, not the capacity needed on retry.
template<class Byte, class Read, class Result>
bool snapshot(std::vector<Byte>& scratch, std::size_t cap, Read read,
              Result success, Result incomplete) {
    static_assert(sizeof(Byte) == 1);
    for (unsigned attempt = 0; attempt < 3; ++attempt) {
        std::size_t size = 0;
        if (read(&size, nullptr) != success || size < 32 || size > cap) break;
        scratch.resize(size);
        const auto result = read(&size, scratch.data());
        if (result == incomplete) continue;
        if (result != success || size > scratch.size() || size < 32) break;
        scratch.resize(size);
        return true;
    }
    scratch.clear();
    return false;
}
}
