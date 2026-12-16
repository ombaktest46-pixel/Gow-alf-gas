#![no_std]

#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {
    extern "C" { fn abort() -> !; }
    unsafe { abort() }
}

/// # Safety
/// Caller lends 256 initialized, aligned u32 samples until return.
#[no_mangle]
pub unsafe extern "C" fn alf_wait_stats(samples: *const [u32; 256]) -> u64 {
    if samples.is_null() { return 0; }
    let mut peak = 0;
    let mut slow = 0u32;
    for &us in &*samples {
        peak = peak.max(us);
        slow += (us >= 1000) as u32;
    }
    (peak as u64) << 32 | slow as u64
}
