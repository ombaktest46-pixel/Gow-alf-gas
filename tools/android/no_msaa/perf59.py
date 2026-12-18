"""EXP59: retain dense safety, optional bounded throughput and low-overhead profiling."""
from pathlib import Path
import sys
root=Path(sys.argv[1])/'gpu/shadps4/video_core'
def edit(p,a,b):
    s=p.read_text()
    if s.count(a)!=1: raise RuntimeError('EXP59 missing/ambiguous anchor: '+a)
    p.write_text(s.replace(a,b))
p=root/'renderer_vulkan/vk_scheduler.cpp'
edit(p,'''    const u64 MaxAndroidInFlightSubmissions = std::min<u64>(cap81,controller81.update(
        alf81::pressure.load(),alf81::frameUs.load(),alf81::targetUs.load(),latency81));''','''    static const bool throughput59=[] {
        const char* v=std::getenv("ALF59_SUBMIT_THROUGHPUT");
        return v && v[0]=='1' && !v[1];
    }();
    const u64 MaxAndroidInFlightSubmissions = std::min<u64>(cap81,controller81.update(
        alf81::pressure.load(),alf81::frameUs.load(),alf81::targetUs.load(),latency81,throughput59));''')
# Log the real backend once, before the existing eligibility checks. Never
# bypass dense arena, writable resource, capture or memo safety checks.
p=root/'renderer_vulkan/vk_rasterizer.cpp'
edit(p,'bool Rasterizer::HelperEligible(const Pipeline* pipeline) const {','''bool Rasterizer::HelperEligible(const Pipeline* pipeline) const {
    static thread_local bool reported59=false;
    if (!reported59) {
        reported59=true;
        std::fprintf(stderr,"ALF59_HELPER requested=%d available=%d dense=%d status=%s\\n",
            int(BindHelperWanted()),int(bind_helper.Available()),int(buffer_cache.UsesDenseArenas()),
            buffer_cache.UsesDenseArenas()?"dense-blocked":bind_helper.Available()?"eligible-checks":"off-or-unavailable");
    }''')
