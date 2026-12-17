import ro.cobrabm.fexdroid.Scale83;
public class ScaleTest {
    public static void main(String[] args) {
        Scale83 scale=new Scale83();
        for(int i=0;i<50;i++) assert scale.observe("540p",i%2==0?-1:1)==null;
        for(int i=0;i<5;i++) assert scale.observe("540p",-1)==null;
        assert "480p".equals(scale.observe("540p",-1));
        for(int i=0;i<50;i++) assert scale.observe("540p",1)==null;
        scale=new Scale83();
        for(int i=0;i<23;i++) assert scale.observe("360p",1)==null;
        assert "424p".equals(scale.observe("360p",1));
    }
}
