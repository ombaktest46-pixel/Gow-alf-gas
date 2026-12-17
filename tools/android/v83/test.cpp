#include "pm4_83.h"
#include <cassert>
#include <vector>
#include <thread>
using namespace alf83;
int main(int argc,char**) {
    if (argc>1) fault("test",0xc0042700,2,0);
    assert(valid(0x8fff0000,1) && valid(0xffff1000,1));
    assert(!valid(0xffff6900,1) && !valid(0xc0042700,5));
    assert(!valid(0xc0002700,6) && valid(0xc0042700,6));
    assert(!valid(0xc0003900,2) && !valid(0xc0024900,4));
    assert(!valid(0xc0013700,3) && valid(0xc0033700,5));
    assert(!valid(0xc0042c00,6) && valid(0xc0052c00,7));
    assert(fits(2,3,5) && !fits(3,3,5) && !fits(size_t(-1),1,5));
    for (unsigned n=2;n<=16384;n++) {
        const Word h=0xc0001000|((n-2)<<16);
        assert(words(h)==n && valid(h,n) && !valid(h,n-1));
    }
    std::array<Word,6> a{0xc0042700,1,2,3,4,5}, b{};
    for (size_t cut=1;cut<6;++cut) {
        auto first=append(b,0,View(a).first(cut),6);
        auto next=append(b,first,View(a).subspan(cut,1),6);
        assert(first==cut && next==1);
        assert(append(b,cut+1,View(a).subspan(cut+1),6)==5-cut && a==b);
        b.fill(0);
    }
    assert(!append(b,0,a,7));
    Commands pool;
    auto worker=[&] {
        for (unsigned i=0;i<1000;i++) {
            Word data[]{i,i+1,i+2};
            View draw(data,2),ce(data+2,1);
            auto keep=pool.copy(draw,ce);
            data[0]=data[2]=99;
            View d(data),empty;
            auto other=pool.copy(d,empty);
            assert(draw[0]==i && ce[0]==i+2 && d[0]==99);
        }
    };
    std::jthread t(worker);
    worker();
}
