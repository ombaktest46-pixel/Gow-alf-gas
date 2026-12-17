#include <jni.h>
#include <fcntl.h>
#include <sys/mman.h>
#include <unistd.h>
#include <cstdint>
#include <atomic>

// One process-lifetime page shared with the renderer child. Never truncate a live mapping.
static std::atomic<uint32_t*> marker{};
extern "C" JNIEXPORT jboolean JNICALL
Java_ro_cobrabm_fexdroid_CombatFx_attach(JNIEnv* env, jclass, jstring name) {
    if (marker.load()) return true;
    const char* path = env->GetStringUTFChars(name, nullptr);
    if (!path) return false;
    int fd = open(path, O_RDWR | O_CLOEXEC | O_CREAT | O_NOFOLLOW, 0600);
    env->ReleaseStringUTFChars(name, path);
    if (fd < 0) return false;
    void* mem = ftruncate(fd, sizeof(uint32_t)) == 0 ?
        mmap(nullptr, sizeof(uint32_t), PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0) : MAP_FAILED;
    close(fd);
    if (mem == MAP_FAILED) return false;
    uint32_t* empty = nullptr;
    if (!marker.compare_exchange_strong(empty, static_cast<uint32_t*>(mem)))
        munmap(mem, sizeof(uint32_t));
    return true;
}
extern "C" JNIEXPORT void JNICALL
Java_ro_cobrabm_fexdroid_CombatFx_press(JNIEnv*, jclass) {
    if (auto p = marker.load()) __atomic_fetch_add(p, 1u, __ATOMIC_RELEASE);
}
// The WAD overlay requires both mod gates. Leave user preferences untouched.
extern "C" JNIEXPORT jint JNICALL
Java_ro_cobrabm_fexdroid_CombatFx_policy(JNIEnv*, jclass, jboolean extreme, jboolean mods, jboolean smoke) {
    return (mods && (extreme || smoke) ? 1 : 0) | (extreme ? 2 : 0);
}
