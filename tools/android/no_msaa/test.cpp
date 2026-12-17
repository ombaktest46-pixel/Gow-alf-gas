#include "no_msaa.h"
#include <cassert>
int main(int argc,char** argv) {
    assert(argc==2);
    const unsigned mode=unsigned(std::atoi(argv[1]));
    assert(alfms::mode()==mode);
    for(unsigned n:{1u,2u,4u,8u}) {
        const unsigned host=alfms::effective(n);
        assert(host==(n==2 && mode==2 ? 1:n));
        assert(alfms::effective(host)==host);
        alfms::stats.pass(n,host,host,host,host,false,n);
    }
    assert(alfms::stats.converted==unsigned(mode==2));
    assert(alfms::stats.multi==(mode==2?2:3));
    alfms::stats.report();
    assert(!alfms::stats.converted && !alfms::stats.multi);
}
