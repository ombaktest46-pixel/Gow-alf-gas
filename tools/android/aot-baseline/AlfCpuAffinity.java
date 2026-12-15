package ro.cobrabm.fexdroid;

import android.content.Context;
import java.util.ArrayList;
import java.util.List;

/** Pin the child process, not the Android launcher. A failed pin is logged and nonfatal. */
public final class AlfCpuAffinity {
    private AlfCpuAffinity() {}
    public static int selected(Context c) {
        int mask = c.getSharedPreferences("alf_performance", Context.MODE_PRIVATE)
            .getInt("cpu_mask", 0);
        return mask >= 0 && mask <= 255 ? mask : 0;
    }
    public static boolean select(Context c, int mask) {
        return mask >= 0 && mask <= 255 && c.getSharedPreferences("alf_performance", Context.MODE_PRIVATE)
            .edit().putInt("cpu_mask", mask).commit();
    }
    public static String hex(int mask) {
        return mask > 0 && mask <= 255 ? Integer.toHexString(mask) : "";
    }
    public static void apply(Context c, ProcessBuilder builder) {
        String mask = hex(selected(c));
        if (mask.isEmpty()) return;
        List<String> original = new ArrayList<>(builder.command());
        List<String> wrapped = new ArrayList<>();
        wrapped.add("/system/bin/sh");
        wrapped.add("-c");
        wrapped.add("mask=\"$1\"; shift; "
            + "echo \"ALF CPU affinity requested mask=$mask\"; "
            + "if /system/bin/taskset -p \"$mask\" \"$$\"; then "
            + "echo 'ALF CPU affinity applied'; "
            + "else echo 'ALF CPU affinity unavailable/rejected; retaining Android scheduling'; fi; "
            + "/system/bin/grep '^Cpus_allowed_list:' /proc/$$/status || true; "
            + "export GOW3_ALF_CPU_MASK=\"$mask\"; exec \"$@\"");
        wrapped.add("alf-affinity");
        wrapped.add(mask);
        wrapped.addAll(original);
        builder.command(wrapped);
    }
}
