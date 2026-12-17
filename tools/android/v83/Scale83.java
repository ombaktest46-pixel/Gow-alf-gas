package ro.cobrabm.fexdroid;

/** Only a launch boundary may change the guest's patched framebuffer size. */
public final class Scale83 {
    private static final String[] LEVELS={"360p","424p","480p","540p"};
    private int up, down, samples;
    private String next;
    public String observe(String current, int vote) {
        if (++samples<=4 || next!=null) return null;
        down=vote<0 ? down+1 : 0;
        up=vote>0 ? up+1 : 0;
        if (down<6 && up<20) return null;
        for (int i=0;i<LEVELS.length;i++) {
            if (!LEVELS[i].equals(current)) continue;
            int j=i+(down>=6?-1:1);
            if (j>=0 && j<LEVELS.length) next=LEVELS[j];
        }
        return next;
    }
}
