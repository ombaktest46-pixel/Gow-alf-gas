#pragma once
#include <cstdint>
namespace alf61 {
using U=std::uint64_t;
// Input is the existing reserve-discounted budget. Never raise its critical
// threshold or change explicit forced-budget / relief settings.
constexpr U soft(U budget) { return budget / 100 * 78; }
constexpr U pressure(U budget) { return budget / 100 * 89; }
// Delay nonessential GC writebacks only with real reported heap headroom.
// Unknown budget and critical pressure always keep the original behavior.
constexpr bool limitWrites(unsigned level,U used,U budget) {
    return level<3 && budget && used<budget-budget/8;
}
constexpr bool canWrite(bool limited,unsigned count) { return !limited || count==0; }
}
