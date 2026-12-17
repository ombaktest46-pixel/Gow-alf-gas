#include "budget.h"
#include "checkpoint.h"
#include <cassert>
#include <cstdint>
int main() {
    std::vector<uint8_t> bytes;
    int calls = 0;
    auto growing = [&](size_t* n, void* data) {
        ++calls;
        if (!data) { *n = calls == 1 ? 32 : 64; return 0; }
        if (*n < 64) return 1;
        *n = 48;
        return 0;
    };
    assert(alf80::snapshot(bytes,64,growing,0,1));
    assert(calls == 4 && bytes.size() == 48);
    calls = 0;
    assert(!alf80::snapshot(bytes,64,[&](size_t* n,void* data) {
        ++calls; *n = 32; return data ? 1 : 0;
    },0,1));
    assert(calls == 6 && bytes.empty());
    for (size_t size : {0u,31u,65u}) {
        assert(!alf80::snapshot(bytes,64,[&](size_t* n,void* data) {
            assert(!data); *n = size; return 0;
        },0,1));
    }
    alf80::QueuePressure q;
    for (unsigned i=0;i<32;++i) q.observe(i<8 ? 2 : 1);
    assert(q.consume(75,false));
    assert(!q.consume(75,false));
    for (unsigned i=0;i<10000;++i) q.observe(3);
    assert(!q.consume(20,true));
    assert(q.consume(90,false));
}
