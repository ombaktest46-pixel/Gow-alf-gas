#include <jni.h>
extern "C" JNIEXPORT jint JNICALL
Java_ro_cobrabm_fexdroid_CombatFx_plan(JNIEnv*, jclass, jboolean cap45, jboolean adaptive, jboolean prewarm) {
    return (cap45 ? 1 : 0) | (adaptive ? 2 : 0) | (prewarm ? 4 : 0);
}
