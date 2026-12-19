"""EXP61: protect useful image residency and bound noncritical GC writebacks.
No guest data, live image references, timeline ordering or upload hashes changed.
"""
from pathlib import Path
import sys
p=Path(sys.argv[1])/'gpu/shadps4/video_core/texture_cache/texture_cache.cpp'
s=p.read_text()
def edit(a,b):
    global s
    if s.count(a)!=1: raise RuntimeError('EXP61 missing/ambiguous anchor: '+a)
    s=s.replace(a,b)
edit('#include "video_core/renderer_vulkan/alf82.h"',
     '#include "video_core/renderer_vulkan/alf82.h"\n#include "video_core/renderer_vulkan/residency61.h"')
start=s.index('void TextureCache::GarbageCollectImages() {')
end=s.index('\nvoid TextureCache::GarbageCollectSamplers()',start)
prefix,suffix=s[:start],s[end:]
s=s[start:end]
# Use the already-discounted budget; retain the 95% critical threshold.
edit('''                trigger_gc_memory = budget / 10 * 7;
                pressure_gc_memory = budget / 100 * 85;''',
'''                const bool protect61=low_memory && !forced_budget && !alf82::options().relief;
                trigger_gc_memory = protect61 ? alf61::soft(budget) : budget / 10 * 7;
                pressure_gc_memory = protect61 ? alf61::pressure(budget) : budget / 100 * 85;''')
edit('    unsigned examined81=0;', '''    unsigned examined81=0, writebacks61=0;
    static thread_local unsigned long long held61=0;
    const bool limited61=alf61::limitWrites(level81,total_used_memory,alf81::budget.load());''')
# Never wait on, untrack or discard a candidate merely because we delay its
# optional cleanup. Required consumers still resolve through the original path.
edit('''        ResolveReadbacks(image.info.guest_address, image.info.guest_size, true,
                         ReadbackSource::CacheCleanup);''',
'''        if (image.SafeToDownload() && !alf61::canWrite(limited61,writebacks61)) {
            ++held61;
            return false;
        }
        ResolveReadbacks(image.info.guest_address, image.info.guest_size, true,
                         ReadbackSource::CacheCleanup);''')
edit('''        if (download) {
            // gow3: synchronously,''','''        if (download && !alf61::canWrite(limited61,writebacks61)) {
            ++held61;
            return false;
        }
        if (download) {
            ++writebacks61;
            // gow3: synchronously,''')
edit('''            gc_report_time = now;''','''            std::fprintf(stderr,"ALF61_GC held_writebacks=%llu pressure=%u limit=%u soft=%llu high=%llu critical=%llu\\n",
                held61,unsigned(level81),unsigned(limited61),
                static_cast<unsigned long long>(trigger_gc_memory),
                static_cast<unsigned long long>(pressure_gc_memory),
                static_cast<unsigned long long>(critical_gc_memory));
            held61=0;
            gc_report_time = now;''')
p.write_text(prefix+s+suffix)
