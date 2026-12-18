#include "alf81.h"
#include <cassert>
#include <memory>
struct Item {
    explicit Item() = default;
    Item(std::unique_ptr<int> p, alf81::U bytes) : id(std::move(p)), size_bytes(bytes) {}
    std::unique_ptr<int> id;
    alf81::U size_bytes{};
    explicit operator bool() const { return bool(id); }
};
int main(int argc, char**) {
    if (argc>1) alf81::stop("injected",-4,34,27);
    using namespace alf81;
    Pressure pressureTest;
    assert(pressureTest.update(699,700,850,950)==0);
    assert(pressureTest.update(950,700,850,950)==3);
    assert(pressureTest.update(920,700,850,950)==3);
    assert(pressureTest.update(900,700,850,950)==2);
    assert(pressureTest.update(815,700,850,950)==1);
    assert(pressureTest.update(671,700,850,950)==0);
    Depth d;
    for(int i=0;i<128;++i) d.update(0,16000,16667,100);
    assert(d.value==8);
    assert(d.update(0,534100,16667,100)==4);
    assert(d.update(0,16000,16667,2000)==3);
    assert(d.update(3,16000,16667,0)==2);
    for (int i=0;i<31;++i) assert(d.update(0,16000,16667,0)==2);
    assert(d.update(0,16000,16667,0)==3);
    Depth throughput;
    for(int i=0;i<128;++i) throughput.update(0,16000,16667,100,true);
    assert(throughput.value==8);
    assert(throughput.update(0,50000,16667,100,true)==6);
    assert(throughput.update(1,50000,16667,100,true)==4);
    assert(throughput.update(2,50000,16667,100,true)==3);
    assert(throughput.update(3,50000,16667,100,true)==2);
    assert(throughput.update(0,50000,16667,2000,true)==2);
    Sweep s{2,64};
    s.spend(20); assert(s.available()); s.spend(80);
    assert(!s.available() && !s.bytes);
    Retired<Item,2> pool;
    Item a{std::make_unique<int>(1),8}, b{std::make_unique<int>(2),9}, out;
    assert(!pool.put(a,16,4,3) && a && !pool.bytes);
    assert(pool.put(a,16,4,4) && !a && pool.bytes==8);
    assert(!pool.put(b,16,4,5) && b);
    assert(!pool.take(out,[](auto& item){return *item.id==2;}));
    assert(pool.take(out,[](auto& item){return *item.id==1;}) && *out.id==1);
    assert(!pool.bytes && pool.put(b,16,4,5));
    assert(!pool.take(out,[](auto&){return true;}));
    pool.clear(); assert(!pool.bytes);
    Counter tick{0};
    publish(tick,15); publish(tick,3);
    assert(tick.load()==15);
}
