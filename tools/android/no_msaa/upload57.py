"""Apply EXP57 upload changes to the already pinned native overlays."""
from pathlib import Path
import sys
root=Path(sys.argv[1])/'gpu/shadps4/video_core'
def edit(p,old,new):
    s=p.read_text()
    if s.count(old)!=1:
        raise RuntimeError(f'EXP57 anchor missing: {p}: {old}')
    p.write_text(s.replace(old,new))
p=root/'renderer_vulkan/alf82.h'
edit(p,'#include "alf81.h"','#include "alf81.h"\n#include "upload57.h"')
edit(p,'    Pacer pacer;', '    Pacer pacer;')
edit(p,'        policy.fps=o.dynamic ? std::min(o.limit,o.maxfps) : o.limit;',
     '''        policy.fps=o.dynamic ? std::min(o.limit,o.maxfps) : o.limit;
        budgetMB.store(alf57::wave(o.upload,32,0));''')
edit(p,'        const U now=alf81::us();','        alf57::flip();\n        const U now=alf81::us();')
edit(p,'        budgetMB.store(o.upload?o.upload:o.mode?((action>>8)&255):32);',
     '''        budgetMB.store(alf57::wave(o.upload,o.mode?((action>>8)&255):32,w.pressure));
        alf57::report(budgetMB.load());''')
p=root/'buffer_cache/buffer_cache.cpp'
edit(p,'''    const auto cap82=alf82::budgetMB.load()*alf81::MiB;
    if (waveBytes && waveBytes+size>cap82) {''',
'''    // Explicit cap applies before the first 64-frame policy update.
    const auto cap82=alf57::wave(alf82::options().upload,alf82::budgetMB.load(),
                                unsigned(alf81::pressure.load()))*alf81::MiB;
    if (size>cap82) alf57::oversize.fetch_add(1,std::memory_order_relaxed);
    if (alf57::drain(waveBytes,size,cap82)) {''')
edit(p,'    waveBytes+=size;', '''    waveBytes+=size;
    alf57::staging.fetch_add(size,std::memory_order_relaxed);''')
p=root/'texture_cache/texture_cache.cpp'
edit(p,'''            if (image.mip_hashes[m] == hash) {
                continue;
            }''','''            if (image.mip_hashes[m] == hash) {
                alf57::reused.fetch_add(mip_size,std::memory_order_relaxed);
                continue;
            }''')
# DetileImage returns unchanged offset for linear images. BC block copies need
# 8/16-byte offset alignment; existing 4096-byte base requirement covers this.
# Tiled, arrays, depth and GPU-dirty compressed sources keep the full path.
edit(p,'''        !image.info.props.is_volume && !image.info.props.is_block &&
        end81<=image.info.guest_size''','''        !image.info.props.is_volume &&
        (!image.info.props.is_block ||
         (alf57::narrowBlock(image.info.props.is_tiled,image.info.props.is_volume,
           image.info.props.is_depth,num_layers,image.info.num_bits,first81,end81,image.info.guest_size)
          && !is_gpu_dirty &&
          !buffer_cache.IsRegionGpuModified(image.info.guest_address,image.info.guest_size))) &&
        end81<=image.info.guest_size''')
edit(p,'    alf82::uploadBytes.fetch_add(payload81,std::memory_order_relaxed);',
'''    alf82::uploadBytes.fetch_add(payload81,std::memory_order_relaxed);
    alf57::payload.fetch_add(payload81,std::memory_order_relaxed);
    alf57::saved.fetch_add(image.info.guest_size-span81,std::memory_order_relaxed);
    if (image.info.props.is_tiled)
        alf57::detile.fetch_add(image.info.guest_size,std::memory_order_relaxed);''')
