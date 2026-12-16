// Integer-only frame-time classification; no allocations or locks.
#[no_mangle]
pub extern "C" fn alf_frame_pressure(frame_us: u32, target_us: u32) -> u32 {
    if target_us == 0 { return 0; }
    let ratio = u64::from(frame_us) * 100 / u64::from(target_us);
    match ratio { 0..=110 => 0, 111..=150 => 1, _ => 2 }
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn pressure() {
        assert_eq!(alf_frame_pressure(16667, 16667), 0);
        assert_eq!(alf_frame_pressure(22000, 16667), 1);
        assert_eq!(alf_frame_pressure(33000, 16667), 2);
        assert_eq!(alf_frame_pressure(u32::MAX, 1), 2);
        assert_eq!(alf_frame_pressure(1, 0), 0);
    }
}

#[repr(C)]
#[derive(Default)]
pub struct AlfMoments {
    sum: f64,
    squares: f64,
    spikes: u64,
}

/// # Safety
/// ms must point to count readable doubles for the duration of this call.
#[no_mangle]
pub unsafe extern "C" fn alf_moments(ms: *const f64, count: usize, threshold: f64) -> AlfMoments {
    let mut result = AlfMoments::default();
    if !ms.is_null() && count != 0 {
        for &value in core::slice::from_raw_parts(ms, count) {
            result.sum += value;
            result.squares += value * value;
            result.spikes += u64::from(value > threshold);
        }
    }
    result
}
