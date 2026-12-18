#pragma once
#include <algorithm>
#include <atomic>
#include <cstdio>
#include <cstdlib>
#include <string_view>

namespace alfms {
inline std::string_view env(const char* k) {
    const char* s=std::getenv(k);
    return s ? s : "";
}
inline unsigned requested() {
    static const unsigned mode=env("ALF_MSAA")=="2"?2:env("ALF_MSAA")=="1"?1:0;
    return mode;
}
inline unsigned mode() {
    // The pinned launch_env verifies the game identity before patch selection.
    static const unsigned m=env("ALF_MSAA_VERIFIED")=="1" &&
        env("GOW3_GAME_TITLE")=="CUSA01715" ? requested() : 0;
    return m;
}
inline const char* cache() {
    return mode()==2?"nomsa-exp41":"guest-exp41";
}
inline bool convert(unsigned n) { return n==2 && mode()==2; }
inline unsigned effective(unsigned n) { return n==1 ? 1 : (convert(n)?1:n); }

// Guest stencil planes are R8, even when their host depth image is D32S8.
// Only mirror the exact non-array surface. Never reinterpret its tiled bytes.
template<class Info>
constexpr bool stencilLayout(const Info& color,const Info& depth) {
    return depth.props.has_stencil && depth.stencil_addr &&
           color.guest_address==depth.stencil_addr && color.pitch==depth.pitch &&
           color.size==depth.size && color.num_samples==2 && depth.num_samples==2 &&
           color.resources.layers==1 && depth.resources.layers==1 &&
           color.resources.levels==1 && depth.resources.levels==1;
}

struct Stats {
    std::atomic<unsigned> single{}, converted{}, fallback{}, multi{}, resolves{}, copies{};
    std::atomic<unsigned> raw{}, effectiveMax{}, color{}, depth{}, pipeline{}, shading{}, aa{};
    static void peak(std::atomic<unsigned>& a,unsigned n) {
        auto old=a.load(std::memory_order_relaxed);
        while (n>old && !a.compare_exchange_weak(old,n,std::memory_order_relaxed)) {}
    }
    void pass(unsigned original,unsigned logical,unsigned c,unsigned d,unsigned raster,
              bool shade,unsigned aaConfig) {
        peak(raw,original); peak(effectiveMax,logical); peak(color,c); peak(depth,d);
        peak(pipeline,raster); peak(shading,shade); peak(aa,aaConfig);
        if (std::max({c,d,raster})>1) {
            ++multi;
            if (requested()) ++fallback;
        } else {
            single.fetch_add(1,std::memory_order_relaxed);
            if (original==2 && logical==1 && mode()==2) converted.fetch_add(1,std::memory_order_relaxed);
        }
    }
    void report() {
        const unsigned n=single.exchange(0), m=multi.exchange(0), f=fallback.exchange(0);
        const unsigned r=raw.exchange(0), e=effectiveMax.exchange(0);
        const char* reason=!requested()?"baseline":!mode()?"identity":
            !f?"none":mode()==1?"guest-msaa-required":r>2?"unsupported-count":"mixed-or-retained";
        std::fprintf(stderr,"ALF83_MSAA requested=%u mode=%u patch=%s pass1=%u passMS=%u converted=%u fallback=%u reason=%s guest_max=%u effective_max=%u aa_max=%u color_max=%u depth_max=%u raster_max=%u sample_shading=%u resolves=%u copies=%u\n",
            requested(),mode(),env("GOW3_MSAA_PATCH_STATUS").empty()?"unknown":std::getenv("GOW3_MSAA_PATCH_STATUS"),
            n,m,converted.exchange(0),f,reason,r,e,aa.exchange(0),color.exchange(0),depth.exchange(0),
            pipeline.exchange(0),shading.exchange(0),resolves.exchange(0),copies.exchange(0));
    }
};
inline Stats stats;
}
