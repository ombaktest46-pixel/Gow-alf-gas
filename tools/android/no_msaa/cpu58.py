"""Apply conservative CPU/readback changes after the pinned EXP57 overlays."""
from pathlib import Path
import sys
root=Path(sys.argv[1])/'gpu'
def replace(s,a,b):
    if s.count(a)!=1: raise RuntimeError('EXP58 missing/ambiguous anchor: '+a)
    return s.replace(a,b)
p=root/'shim/gow3_ub2_cpu_policy.h'
s=p.read_text()
# Only the topology-validated and baseline-intersected GpuComm mask may
# include the prime. A relative frequency cap alone is not a reason to
# remove it; Android still controls clocks, thermal and task placement.
s=replace(s,'        AlfSmartHotMask(target,scores,caps,state.owned);',
'''        if (std::strcmp(role,"GpuComm")!=0)
            AlfSmartHotMask(target,scores,caps,state.owned);''')
p.write_text(s)
p=root/'shadps4/video_core/texture_cache/texture_cache.cpp'
s=p.read_text()
a=s.index('bool TextureCache::ResolveReadbacks(')
b=s.index('\nvoid TextureCache::CancelReadbacks(',a)
part=s[a:b]
# CPU callers still preflight before dispatching a synchronous GpuComm job.
# Renderer callers already run in the owner context; use one lock and scan.
# Stale-mode legacy branch remains untouched even though EXP56 forces it off.
part=replace(part,'''    {
        std::scoped_lock lock{readback_mutex};
        // Stale mode''','''    if (!assume_locks || stale_readbacks) {
        std::scoped_lock lock{readback_mutex};
        // Stale mode''')
part=replace(part,'''        bool waited = false;
        u64 wait_ns = 0;''','''        const u64 required58=pending_readbacks.RequiredTick(address,size,exact);
        if (!required58) return false;
        bool waited = false;
        u64 wait_ns = 0;''')
part=replace(part,'''        if (const u64 tick = pending_readbacks.RequiredTick(address, size, exact)) {''','''        if (const u64 tick = required58) {''')
part=replace(part,'''        if (diag) readback_sources.Record(source, waited, wait_ns, size);
    };
    if (assume_locks) resolve();
    else liverpool->SendCommand<true>(resolve);
    return true;''','''        if (diag) readback_sources.Record(source, waited, wait_ns, size);
        return true;
    };
    if (assume_locks) return resolve();
    liverpool->SendCommand<true>([&resolve] { (void)resolve(); });
    return true;''')
p.write_text(s[:a]+part+s[b:])
# absolute.patch already installs the empty-sampler early return.
# Verify it is present instead of inserting the same optimization twice.
p=root/'shadps4/video_core/renderer_vulkan/vk_rasterizer.cpp'
s=p.read_text()
start=s.index('void Rasterizer::BindSamplers(')
body=s.index('{',start)
if not s[body+1:].lstrip().startswith('if (stage.samplers.empty()) return;'):
    raise RuntimeError('EXP58: existing sampler early return missing')
print('EXP58 CPU/readback overlay: existing sampler early return verified')
