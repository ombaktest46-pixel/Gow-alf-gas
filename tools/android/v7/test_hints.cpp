#include "hints.h"
#include <cassert>
int main() {
    char path[]="/tmp/alf-hints-XXXXXX";
    int fd=mkstemp(path);
    assert(fd>=0);
    close(fd);
    setenv("GOW3_ALF_HINTS",path,1);
    alf70::CombatHints first;
    first.note(5);
    first.attack=true;
    first.note(6);
    first.note(0);
    first.save();
    alf70::CombatHints second;
    assert(!second.match(5) && second.match(6) && !second.match(0));
    assert(truncate(path,3)==0);
    alf70::CombatHints corrupt;
    assert(!corrupt.match(6));
    unlink(path);
}
