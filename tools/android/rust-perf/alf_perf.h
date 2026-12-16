#pragma once
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
uint32_t alf_frame_pressure(uint32_t frame_us, uint32_t target_us);
typedef struct AlfMoments {
    double sum, squares;
    uint64_t spikes;
} AlfMoments;
AlfMoments alf_moments(const double* ms, uintptr_t count, double threshold);
#ifdef __cplusplus
}
#endif
