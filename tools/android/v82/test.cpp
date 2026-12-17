#include "alf82.h"
#include <cassert>
#include <deque>
int main(){
    using namespace alf82;
    std::deque<U> q;
    U waited=0;
    for(unsigned i=1;i<=100;i++){
        retire(q,i*3,waited,2,[&](U t){waited=t;});
        assert(q.size()==1 && waited==3*(i-1));
    }
    retire(q,303,waited,1,[&](U t){waited=t;});
    assert(waited==303 && q.empty());
    for(unsigned fps=20;fps<=60;fps++){
        Pacer p;
        auto t=Pacer::Clock::now();
        assert(p.next(t,fps,true)==t);
        assert(p.next(t,fps,true)==t+nanoseconds(1000000000/fps));
        assert(p.next(t+seconds(1),fps,true)==t+seconds(1));
    }
    assert(poolCap(3,1600131072,1870659584)==8*alf81::MiB);
    assert(poolCap(3,99,100)==0);
    Window w{35340,106136,339506,35808,0,16666,3,2,1,99,51,1112};
    assert(decide(w)==0x01040801);
}
