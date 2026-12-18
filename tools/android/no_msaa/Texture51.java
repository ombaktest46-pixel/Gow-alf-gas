package ro.cobrabm.fexdroid;

import java.util.Map;

public final class Texture51 {
    private Texture51() {}

    public static String configure(Map<String,String> env, String value) {
        String mode = value == null ? "4" : value;
        if (mode.length() != 1 || "01234".indexOf(mode) < 0) mode = "0";
        env.remove("GOW3_ALF_VERY_LOW_TEXTURE");
        env.remove("ALF4_MIP");
        env.remove("ALF5_ABSOLUTE");
        if ("1".equals(mode) || "2".equals(mode)) env.put("GOW3_ALF_VERY_LOW_TEXTURE",mode);
        if ("3".equals(mode) || "4".equals(mode)) env.put("ALF4_MIP","1");
        if ("4".equals(mode)) env.put("ALF5_ABSOLUTE","1");
        env.put("ALF51_TEXTURE",mode);
        return mode;
    }
}
