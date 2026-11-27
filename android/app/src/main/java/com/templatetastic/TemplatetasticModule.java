package com.templatetastic;

import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.RectF;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.Typeface;
import android.util.Base64;
import android.util.DisplayMetrics;

import com.facebook.react.bridge.Arguments;
import com.facebook.react.bridge.Promise;
import com.facebook.react.bridge.ReactApplicationContext;
import com.facebook.react.bridge.ReactContextBaseJavaModule;
import com.facebook.react.bridge.ReactMethod;
import com.facebook.react.bridge.ReadableMap;
import com.facebook.react.bridge.WritableArray;
import com.facebook.react.bridge.WritableMap;

import java.io.File;
import java.io.FileOutputStream;

/**
 * Draws a page template (dots, lines, grid, isometric dots, music staves, Cornell,
 * blank) at the device's page size and saves it as a PNG.
 *
 * Spacing is in millimetres: the Manta (1920 x 2560) and Nomad (1404 x 1872) are
 * both 300 pixels per inch, so 1 mm = 11.81 px on either.
 */
public class TemplatetasticModule extends ReactContextBaseJavaModule {
    private Typeface bold, semi;

    public TemplatetasticModule(ReactApplicationContext ctx) {
        super(ctx);
    }

    @Override
    public String getName() {
        return "TemplatetasticNative";
    }

    private Typeface loadFont(String base64, String name) throws Exception {
        File out = new File(getReactApplicationContext().getCacheDir(), name + ".ttf");
        if (!out.exists() || out.length() == 0) {
            byte[] bytes = Base64.decode(base64, Base64.DEFAULT);
            try (FileOutputStream fos = new FileOutputStream(out)) {
                fos.write(bytes);
            }
        }
        return Typeface.createFromFile(out);
    }

    /** Load the two bundled Jost weights. Call once before render. */
    @ReactMethod
    public void init(String boldB64, String semiB64, Promise promise) {
        try {
            if (bold == null) bold = loadFont(boldB64, "Jost-Bold");
            if (semi == null) semi = loadFont(semiB64, "Jost-SemiBold");
            promise.resolve(true);
        } catch (Exception e) {
            promise.reject("FONT_FAILED", e.getClass().getSimpleName() + ": " + e.getMessage(), e);
        }
    }

    /** Page size in pixels, portrait: {width, height}. */
    @ReactMethod
    public void pageSize(Promise promise) {
        DisplayMetrics m = getReactApplicationContext().getResources().getDisplayMetrics();
        WritableMap r = Arguments.createMap();
        r.putInt("width", Math.min(m.widthPixels, m.heightPixels));
        r.putInt("height", Math.max(m.widthPixels, m.heightPixels));
        promise.resolve(r);
    }

    @ReactMethod
    public void cacheDir(Promise promise) {
        promise.resolve(getReactApplicationContext().getCacheDir().getAbsolutePath());
    }

    @ReactMethod
    public void exists(String path, Promise promise) {
        promise.resolve(new File(path).exists());
    }

    @ReactMethod
    public void deleteFile(String path, Promise promise) {
        try {
            promise.resolve(new File(path).delete());
        } catch (Throwable e) {
            promise.resolve(false);
        }
    }

    private static final float PX_PER_MM = 300f / 25.4f;

    private static Paint linePaint(int grey, float width) {
        Paint p = new Paint(); // no anti-aliasing: straight lines stay crisp on e-ink
        p.setColor(Color.rgb(grey, grey, grey));
        p.setStrokeWidth(width);
        p.setStyle(Paint.Style.STROKE);
        return p;
    }

    private static float snap(float v) {
        return Math.round(v) + 0.5f;
    }

    /**
     * spec: width, height (page px); pattern; spacing (mm); shade (0-255); weight (1-3);
     *       marginTop/Bottom/Left/Right (mm); header, marginLine, centreLine (booleans);
     *       optional outWidth (scale the page down for a preview) or cropX/cropY/cropW/cropH
     *       (an actual-size close-up).
     */
    @ReactMethod
    public void render(ReadableMap spec, String outPath, Promise promise) {
        try {
            int w = spec.getInt("width"), h = spec.getInt("height");
            String pattern = spec.getString("pattern");
            float s = (float) spec.getDouble("spacing") * PX_PER_MM;
            int grey = spec.getInt("shade");
            int weight = spec.getInt("weight");
            float mt = (float) spec.getDouble("marginTop") * PX_PER_MM, mb = (float) spec.getDouble("marginBottom") * PX_PER_MM;
            float ml = (float) spec.getDouble("marginLeft") * PX_PER_MM, mr = (float) spec.getDouble("marginRight") * PX_PER_MM;
            boolean header = spec.getBoolean("header"), marginLine = spec.getBoolean("marginLine"), centreLine = spec.getBoolean("centreLine");
            boolean crop = spec.hasKey("cropW");
            int cw = crop ? spec.getInt("cropW") : w, ch = crop ? spec.getInt("cropH") : h;

            Bitmap bmp = Bitmap.createBitmap(cw, ch, Bitmap.Config.ARGB_8888);
            Canvas c = new Canvas(bmp);
            c.drawColor(Color.WHITE);
            if (crop) c.translate(-spec.getInt("cropX"), -spec.getInt("cropY"));

            float lw = weight == 1 ? 2 : weight == 2 ? 3 : 5;
            float dotR = weight == 1 ? 2.5f : weight == 2 ? 3.5f : 5f;
            Paint line = linePaint(grey, lw);
            Paint strong = linePaint(Math.max(0, grey - 51), lw + 1);
            Paint dot = new Paint(Paint.ANTI_ALIAS_FLAG);
            dot.setColor(Color.rgb(grey, grey, grey));

            float x0 = ml, x1 = w - mr, y0 = mt, y1 = h - mb;
            float top = y0;

            if (header) {
                float hy = y0 + 20 * PX_PER_MM;
                c.drawLine(x0, snap(hy), x1, snap(hy), strong);
                // a date line at the right of the header, with a small label
                float dx = x1 - Math.max(45 * PX_PER_MM, (x1 - x0) * 0.3f);
                float ly = hy - 6 * PX_PER_MM;
                c.drawLine(dx, snap(ly), x1 - 3 * PX_PER_MM, snap(ly), line);
                if (semi != null) {
                    Paint t = new Paint(Paint.ANTI_ALIAS_FLAG);
                    t.setTypeface(semi);
                    t.setTextSize(3.2f * PX_PER_MM);
                    t.setLetterSpacing(0.15f);
                    t.setColor(Color.rgb(Math.max(0, grey - 51), Math.max(0, grey - 51), Math.max(0, grey - 51)));
                    c.drawText("DATE", dx, ly - 2 * PX_PER_MM, t);
                }
                y0 = hy;
            }

            float ww = x1 - x0, hh = y1 - y0;
            switch (pattern) {
                case "dots": {
                    int nx = (int) (ww / s), ny = (int) (hh / s);
                    float ox = x0 + (ww - nx * s) / 2, oy = y0 + (hh - ny * s) / 2;
                    for (int j = 0; j <= ny; j++)
                        for (int i = 0; i <= nx; i++) c.drawCircle(ox + i * s, oy + j * s, dotR, dot);
                    break;
                }
                case "isodots": {
                    float rs = s * 0.8660254f;
                    int nx = (int) (ww / s), ny = (int) (hh / rs);
                    float ox = x0 + (ww - nx * s) / 2, oy = y0 + (hh - ny * rs) / 2;
                    for (int j = 0; j <= ny; j++) {
                        float off = (j % 2 == 1) ? s / 2 : 0;
                        for (int i = 0; i <= nx; i++) {
                            float x = ox + i * s + off;
                            if (x <= x1 + 0.5f) c.drawCircle(x, oy + j * rs, dotR, dot);
                        }
                    }
                    break;
                }
                case "grid": {
                    int nx = (int) (ww / s), ny = (int) (hh / s);
                    float ox = x0 + (ww - nx * s) / 2, oy = y0 + (hh - ny * s) / 2;
                    for (int i = 0; i <= nx; i++) c.drawLine(snap(ox + i * s), oy, snap(ox + i * s), oy + ny * s, line);
                    for (int j = 0; j <= ny; j++) c.drawLine(ox, snap(oy + j * s), ox + nx * s, snap(oy + j * s), line);
                    break;
                }
                case "lines":
                case "cornell": {
                    float summary = "cornell".equals(pattern) ? y1 - hh * 0.22f : -1;
                    for (float y = y0 + s; y <= y1 + 0.5f; y += s) c.drawLine(x0, snap(y), x1, snap(y), line);
                    if (summary > 0) {
                        // snap the summary rule onto a line so the ruling stays even
                        float sy = y0 + Math.round((summary - y0) / s) * s;
                        c.drawLine(x0, snap(sy), x1, snap(sy), strong);
                        float cue = x0 + ww * 0.3f;
                        c.drawLine(snap(cue), y0, snap(cue), sy, strong);
                    }
                    break;
                }
                case "music": {
                    float gap = s / 4; // spacing = height of one staff
                    float pitch = s * 2.2f;
                    int n = (int) ((hh - s) / pitch) + 1;
                    float oy = y0 + (hh - ((n - 1) * pitch + s)) / 2;
                    for (int k = 0; k < n; k++)
                        for (int l = 0; l < 5; l++) {
                            float y = oy + k * pitch + l * gap;
                            c.drawLine(x0 + (ml < 1 ? 5 * PX_PER_MM : 0), snap(y), x1 - (mr < 1 ? 5 * PX_PER_MM : 0), snap(y), line);
                        }
                    break;
                }
                default: // blank
                    break;
            }

            if (marginLine) {
                float mx = x0 + 25 * PX_PER_MM;
                c.drawLine(snap(mx), header ? y0 : top, snap(mx), y1, strong);
            }
            if (centreLine) c.drawLine(snap(w / 2f), header ? y0 : top, snap(w / 2f), y1, strong);

            if (!crop && spec.hasKey("outWidth")) {
                int ow = spec.getInt("outWidth"), oh = Math.round(h * ow / (float) w);
                Bitmap small = Bitmap.createScaledBitmap(bmp, ow, oh, true);
                bmp.recycle();
                bmp = small;
            }
            File out = new File(stripScheme(outPath));
            File dir = out.getParentFile();
            if (dir != null && !dir.exists() && !dir.mkdirs()) throw new IllegalStateException("cannot make folder " + dir);
            // Replacing: delete the old file first so the new one is a new file. The tablet keeps
            // its own copy of a template or cover under the file's id, and a file written over in
            // place keeps its id, so the tablet would go on showing the old picture. Deleting needs
            // FILE:DELETE; without it the file is written over in place.
            boolean fresh = true;
            if (out.exists()) {
                try {
                    fresh = out.delete();
                } catch (SecurityException e) {
                    fresh = false;
                }
            }
            try (FileOutputStream fos = new FileOutputStream(out, false)) {
                bmp.compress(Bitmap.CompressFormat.PNG, 100, fos);
                fos.getFD().sync();
            }
            bmp.recycle();
            WritableMap res = Arguments.createMap();
            res.putString("path", out.getPath());
            res.putBoolean("fresh", fresh);
            promise.resolve(res);
        } catch (Throwable e) {
            promise.reject("RENDER_FAILED", e.getClass().getSimpleName() + ": " + e.getMessage(), e);
        }
    }

    private static String stripScheme(String p) {
        return p.startsWith("file://") ? p.substring(7) : p;
    }

    /** Sub-folders of a folder (names only, sorted, hidden ones left out). */
    @ReactMethod
    public void listFolders(String path, Promise promise) {
        WritableArray out = Arguments.createArray();
        File[] fs = new File(path).listFiles();
        if (fs != null) {
            java.util.List<String> names = new java.util.ArrayList<>();
            for (File f : fs) if (f.isDirectory() && !f.getName().startsWith(".")) names.add(f.getName());
            java.util.Collections.sort(names, String.CASE_INSENSITIVE_ORDER);
            for (String n : names) out.pushString(n);
        }
        promise.resolve(out);
    }

    @ReactMethod
    public void makeFolder(String path, Promise promise) {
        File f = new File(path);
        promise.resolve(f.isDirectory() || f.mkdirs());
    }

    @ReactMethod
    public void readText(String path, Promise promise) {
        try {
            File f = new File(path);
            if (!f.exists()) { promise.resolve(null); return; }
            byte[] b = new byte[(int) f.length()];
            try (java.io.FileInputStream in = new java.io.FileInputStream(f)) {
                int off = 0;
                while (off < b.length) { int r = in.read(b, off, b.length - off); if (r < 0) break; off += r; }
            }
            promise.resolve(new String(b, java.nio.charset.StandardCharsets.UTF_8));
        } catch (Throwable e) {
            promise.reject("READ_FAILED", e.getClass().getSimpleName() + ": " + e.getMessage(), e);
        }
    }

    @ReactMethod
    public void writeText(String path, String text, Promise promise) {
        try {
            File f = new File(path);
            File dir = f.getParentFile();
            if (dir != null && !dir.exists()) dir.mkdirs();
            try (FileOutputStream fos = new FileOutputStream(f, false)) {
                fos.write(text.getBytes(java.nio.charset.StandardCharsets.UTF_8));
            }
            promise.resolve(true);
        } catch (Throwable e) {
            promise.reject("WRITE_FAILED", e.getClass().getSimpleName() + ": " + e.getMessage(), e);
        }
    }
}
