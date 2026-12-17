// Caller owns this aligned window for the duration of one synchronous call.
// Scheduling hints never determine completion, visibility or emulated time.
#[no_mangle]
pub unsafe extern "C" fn alf70_budget(frames: *const [u32; 64], target: u32, backlog: u32) -> u32 {
    if frames.is_null() || target == 0 { return 4; }
    let limit = target.saturating_add(target / 4);
    let late = (&*frames).iter().fold(0u32, |n, &v| n + (v > limit) as u32);
    if late >= 16 || backlog >= 6 { 4 }
    else if late >= 4 || backlog >= 3 { 12 }
    else { 32 }
}
