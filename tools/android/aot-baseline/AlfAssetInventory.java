package ro.cobrabm.fexdroid;

import android.content.Context;
import android.os.Handler;
import android.os.Looper;
import java.io.*;
import java.nio.file.*;
import java.nio.file.attribute.BasicFileAttributes;
import java.util.Locale;
import java.util.function.Consumer;

/** Read only filenames and sizes; never read or export asset content. */
public final class AlfAssetInventory {
    private static final int LIMIT = 30000;
    private AlfAssetInventory() {}
    public static void scan(Context context, String folder, Consumer<String> done) {
        new Thread(() -> {
            String message;
            File logs = new File(context.getFilesDir(), "gow3port/logs");
            File temp = new File(logs, "alf-asset-inventory.tmp");
            File output = new File(logs, "alf-asset-inventory.tsv");
            try {
                Path root = Paths.get(folder).toRealPath();
                if (!Files.isDirectory(root)) throw new IOException("Game folder unavailable");
                if (!logs.isDirectory() && !logs.mkdirs()) throw new IOException("Cannot create logs");
                final int[] count = {0};
                final boolean[] truncated = {false};
                try (BufferedWriter out = Files.newBufferedWriter(temp.toPath())) {
                    out.write("relative_path\tbytes\n");
                    Files.walkFileTree(root, new SimpleFileVisitor<Path>() {
                        @Override public FileVisitResult preVisitDirectory(Path dir, BasicFileAttributes attrs) {
                            if (dir.equals(root)) return FileVisitResult.CONTINUE;
                            String name = dir.getFileName().toString().toLowerCase(Locale.ROOT);
                            return name.equals("sce_sys") || name.equals("sce_module") || name.equals("saves")
                                ? FileVisitResult.SKIP_SUBTREE : FileVisitResult.CONTINUE;
                        }
                        @Override public FileVisitResult visitFile(Path file, BasicFileAttributes attrs) throws IOException {
                            if (!attrs.isRegularFile() || file.getFileName().toString().equalsIgnoreCase("eboot.bin"))
                                return FileVisitResult.CONTINUE;
                            if (count[0] >= LIMIT) {
                                truncated[0] = true;
                                return FileVisitResult.TERMINATE;
                            }
                            String relative = root.relativize(file).toString().replace('\t',' ').replace('\n',' ').replace('\r',' ');
                            out.write(relative + "\t" + attrs.size() + "\n");
                            ++count[0];
                            return FileVisitResult.CONTINUE;
                        }
                    });
                    out.write("# files=" + count[0] + " truncated=" + truncated[0] + "\n");
                }
                Files.move(temp.toPath(), output.toPath(), StandardCopyOption.REPLACE_EXISTING);
                message = "Asset inventory saved: " + count[0] + " files. Export logs.";
            } catch (Exception ex) {
                temp.delete();
                message = "Asset scan failed: " + ex.getClass().getSimpleName();
            }
            final String result = message;
            new Handler(Looper.getMainLooper()).post(() -> done.accept(result));
        }, "AlfAssetInventory").start();
    }
}
