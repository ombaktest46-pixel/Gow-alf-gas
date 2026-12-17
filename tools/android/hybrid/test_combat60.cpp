#include "combat60.h"
#include <cassert>
int main() {
    combat60::Window w;
    for(unsigned i=0;i<36;i++) {
        const auto phase=i/12;
        w.push({16667+phase,10,5,2,3,100},i<12?0:i<17?1:2);
        if(i==11) assert(!w.left);
        if(i==23) assert(w.left==12);
    }
    assert(!w.left && w.sequence==1);
    w.push({},3);
    assert(w.left==23 && w.sequence==3);
}
