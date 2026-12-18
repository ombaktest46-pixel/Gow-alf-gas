"""EXP53 native overlay, applied after fix51.patch. Fail on anchor drift."""
from pathlib import Path
import sys
p = Path(sys.argv[1]) / 'gpu/shadps4/video_core/renderer_vulkan/vk_rasterizer.cpp'
s = p.read_text()
def edit(old, new):
    global s
    if s.count(old) != 1:
        raise RuntimeError("EXP53 anchor missing: " + old)
    s = s.replace(old, new)
edit('''        if (res.is_written || res.is_atomic || res.is_depth || res.is_array || res.needs_native ||
            !img.Address() || img.base_level || img.GetType()!=AmdGpu::ImageType::Color2D ||
            (fmt!=AmdGpu::DataFormat::FormatBc1 && fmt!=AmdGpu::DataFormat::FormatBc3 && fmt!=AmdGpu::DataFormat::FormatBc5 &&
             fmt!=AmdGpu::DataFormat::FormatBc7)) {
            material_mip=0;
            return;
        }
        material_mip=std::min(material_mip,ultra4::level(img.width+1,img.height+1,img.NumViewLevels(false),absolute));''','''        using R = ultra4::Reason;
        const auto reject = [&](R why) { ultra4::reject(why); material_mip=0; };
        if (res.is_written || res.is_atomic || res.is_depth) {
            reject(R::render_target); return;
        }
        if (res.is_array || res.needs_native || !img.Address() || img.base_level ||
            img.GetType()!=AmdGpu::ImageType::Color2D) {
            reject(R::incompatible_layout); return;
        }
        if (fmt!=AmdGpu::DataFormat::FormatBc1 && fmt!=AmdGpu::DataFormat::FormatBc3 &&
            fmt!=AmdGpu::DataFormat::FormatBc5 && fmt!=AmdGpu::DataFormat::FormatBc7) {
            reject(R::format_unsupported); return;
        }
        const auto levels=img.NumViewLevels(false);
        if (levels<2) { reject(R::no_mip); return; }
        const auto target=ultra4::level(img.width+1,img.height+1,levels,absolute);
        if (!target) { reject(R::unknown); return; }
        material_mip=std::min(material_mip,target);''')
edit('''            const bool allow=target && scene && cb_descs[0].first && filtered &&
                !ssharp.force_unnormalized.Value() &&
                ssharp.MinLod()<float(target);''','''            const bool mip_eligible=filtered || (ultra4::absolute() && !sampler.is_depth &&
                ssharp.mip_filter!=AmdGpu::MipFilter::None);
            const bool allow=target && scene && cb_descs[0].first && mip_eligible &&
                !ssharp.force_unnormalized.Value() &&
                ssharp.MinLod()<float(target);
            if (material_mip && !allow) {
                if (!target || ssharp.mip_filter==AmdGpu::MipFilter::None)
                    ultra4::reject(ultra4::Reason::no_mip);
                else if (ssharp.force_unnormalized.Value() || sampler.is_depth)
                    ultra4::reject(ultra4::Reason::incompatible_layout);
                else ultra4::reject(ultra4::Reason::unknown);
            }''')
# Restore the proven scene-sampler path for every preset. A shared stage can
# contain an unrelated small/single-level image; it must not veto all samplers.
# Preserve guest min/max, depth, unnormalized, clip and framebuffer guards.
edit('''        int coarse=alf_scene && filtered ? alf_texture_level : 0;
        if (ultra) {''','''        int coarse=alf_scene && filtered ? alf_texture_level : 0;
        if (ultra4::requested()) {''')
edit('''            const unsigned target=unsigned(std::clamp(ssharp.MaxLod(),0.f,float(material_mip)));''','''            const unsigned target=ultra4::actual(ultra4::requested(),ssharp.MaxLod(),ssharp.MinLod());''')
edit('''            const bool mip_eligible=filtered || (ultra4::absolute() && !sampler.is_depth &&
                ssharp.mip_filter!=AmdGpu::MipFilter::None);''','''            const bool mip_eligible=filtered || (ultra && !sampler.is_depth &&
                ssharp.mip_filter!=AmdGpu::MipFilter::None);''')
edit('''            const bool allow=target && scene && cb_descs[0].first && mip_eligible &&''','''            const bool allow=target && scene && cb_descs[0].first && !stage.images.empty() && mip_eligible &&''')
edit('''    if (ultra) ultra4::record(stage.samplers.size(),raised,high,highest);''','''    if (ultra4::requested()) ultra4::record(stage.samplers.size(),raised,high,highest);''')
# EXP54 no longer uses the shared stage mip to choose the sampler clamp.
# Sample the old descriptor-rejection diagnostics rather than scanning every
# draw; actual per-sampler applied/max counters remain unchanged.
edit('''    unsigned material_mip = ultra4::enabled() &&''','''    static thread_local unsigned alf55_diag_tick=0;
    const bool alf55_sample=(++alf55_diag_tick & 63u)==0;
    unsigned material_mip = alf55_sample && ultra4::enabled() &&''')
p.write_text(s)
