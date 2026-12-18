"""Correct explicit queue selection without bypassing mandatory Vulkan waits."""
from pathlib import Path
import sys
p=Path(sys.argv[1])/'gpu/shadps4/video_core/renderer_vulkan/alf82.h'
s=p.read_text()
def edit(a,b):
    global s
    if s.count(a)!=1: raise RuntimeError('EXP60 missing/ambiguous anchor: '+a)
    s=s.replace(a,b)
edit('#include "upload57.h"','#include "upload57.h"\n#include "queue60.h"')
edit('''        unsigned limit=std::min(requested?requested:policy.frames,std::max(1u,capacity));
        if(o.low) limit=1;''','''        const unsigned limit=alf60stable::queue(requested,policy.frames,capacity,o.low);''')
edit('''fence_us=%llu capacity=%u\\n",'''.replace('\\\\','\\'),
     '''fence_us=%llu capacity=%u low=%u\\n",'''.replace('\\\\','\\'))
edit('L(fenceUs.exchange(0)),capacity);','L(fenceUs.exchange(0)),capacity,unsigned(o.low));')
p.write_text(s)
