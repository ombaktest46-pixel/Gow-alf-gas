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
