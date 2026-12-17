// One immutable sample window per 64 real flips. No guest pointers or owned memory.
#[repr(C)]
pub struct Window82 {
    pub p50:u32, pub p95:u32, pub p99:u32, pub cpu:u32, pub gpu:u32,
    pub period:u32, pub pressure:u32, pub peak:u32, pub mode:u32, pub thermal:u32,
    pub cpu_cap_pct:u32, pub uploaded_mb:u32,
}
#[no_mangle]
pub extern "C" fn alf82_policy(w:Window82)->u32 {
    let t=w.period as u64;
    let busy=w.cpu.max(w.gpu) as u64;
    let constrained=(w.cpu_cap_pct>0 && w.cpu_cap_pct<60) || (3..=6).contains(&w.thermal);
    let variance=w.p95.saturating_sub(w.p50);
    let overloaded=w.pressure>=3 || busy*10>t*11 || w.p95 as u64*4>t*5 ||
        (constrained && busy*10>t*9) || (variance as u64>t && w.peak>=2);
    // Avoid raising Auto queue depth on missing timestamps, or when CPU work
    // already consumes nearly the entire presentation period.
    let measured=w.cpu>0 && w.gpu>0;
    let spare=w.pressure<2 && !constrained && w.p95 as u64*10<=t*11 &&
        busy*10<t*9 && (w.p99 as u64)<t*2;
    let q=if w.pressure>=3 || (overloaded && w.mode>=3) {1}
          else if measured && spare && w.peak>=2 && w.mode==2 {3} else {2};
    let mb=if w.pressure>=3 {8} else if overloaded || w.pressure>=2 {16}
           else if w.uploaded_mb>256 && measured && spare {48} else {32};
    let warm=if overloaded {4} else if spare {32} else {12};
    q | (mb<<8) | (warm<<16) | (if overloaded {1} else if spare {2} else {0})<<24
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn throughput_requires_headroom() {
        let sample=|gpu| Window82{p50:16666,p95:17000,p99:19000,cpu:7000,gpu,period:16666,
            pressure:0,peak:2,mode:2,thermal:0,cpu_cap_pct:95,uploaded_mb:300};
        assert_eq!(alf82_policy(sample(0)) & 0xffff,0x2002);
        assert_eq!(alf82_policy(sample(12000)) & 0xffff,0x3003);
        assert_eq!(alf82_policy(sample(21500)) & 0xffff,0x1002);
    }
    #[test]
    fn pressure_limits() {
        let w=Window82{p50:35340,p95:106136,p99:339506,cpu:35808,gpu:0,period:16666,
            pressure:3,peak:2,mode:1,thermal:99,cpu_cap_pct:51,uploaded_mb:1112};
        assert_eq!(alf82_policy(w),0x01040801);
    }
}
