#include "video_core/texture_cache/readback_queue.h"
#include <memory>
#include <cassert>
int main() {
    VideoCore::ReadbackQueue<std::unique_ptr<int>> q;
    int done=0;
    auto drain=[&](int n) {
        q.Retire([&](auto tick){return tick<=unsigned(n);},[&](auto& e){
            assert(*e.payload == done++);
        });
    };
    for (int i=0;i<8192;i++) {
        if (!q.CanFit(16)) {
            assert(q.BudgetWaitTick(16)==unsigned(done+1));
            drain(done+17);
        }
        q.Push(i*4096,16,i+1,std::make_unique<int>(i));
        assert(q.RequiredTick(i*4096,1,true)==unsigned(i+1));
        if (i%3==0) q.Cancel(i*4096,1,[](auto&){},true);
    }
    drain(8192);
    assert(done==8192 && !q.Bytes());
}
