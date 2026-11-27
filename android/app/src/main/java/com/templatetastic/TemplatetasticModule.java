package com.templatetastic;

import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.RectF;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.DashPathEffect;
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

    private static int gi(ReadableMap m, String k, int d) {
        return m.hasKey(k) ? m.getInt(k) : d;
    }

    private static float gf(ReadableMap m, String k, float d) {
        return m.hasKey(k) ? (float) m.getDouble(k) : d;
    }

    private static boolean gb(ReadableMap m, String k, boolean d) {
        return m.hasKey(k) ? m.getBoolean(k) : d;
    }

    private static String gs(ReadableMap m, String k, String d) {
        return m.hasKey(k) ? m.getString(k) : d;
    }

    /** Anti-aliased stroke for slanted lines and curves. */
    private static Paint aa(int grey, float width) {
        Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
        p.setColor(Color.rgb(grey, grey, grey));
        p.setStrokeWidth(width);
        p.setStyle(Paint.Style.STROKE);
        return p;
    }

    private static Paint dashed(int grey, float width) {
        Paint p = aa(grey, width);
        p.setPathEffect(new DashPathEffect(new float[] {12, 18}, 0));
        return p;
    }

    /** Small spaced capitals, for labels on a page. */
    private void label(Canvas c, String text, float x, float y, int g) {
        if (semi == null) return;
        Paint t = new Paint(Paint.ANTI_ALIAS_FLAG);
        t.setTypeface(semi);
        t.setTextSize(3.2f * PX_PER_MM);
        t.setLetterSpacing(0.15f);
        t.setColor(Color.rgb(g, g, g));
        c.drawText(text, x, y, t);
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
            boolean cornell = "cornell".equals(pattern);
            boolean header = spec.getBoolean("header") || cornell, marginLine = spec.getBoolean("marginLine"), centreLine = spec.getBoolean("centreLine");
            boolean crop = spec.hasKey("cropW");
            int cw = crop ? spec.getInt("cropW") : w, ch = crop ? spec.getInt("cropH") : h;

            Bitmap bmp = Bitmap.createBitmap(cw, ch, Bitmap.Config.ARGB_8888);
            Canvas c = new Canvas(bmp);
            c.drawColor(Color.WHITE);
            if (crop) c.translate(-spec.getInt("cropX"), -spec.getInt("cropY"));

            float lw = weight == 1 ? 2 : weight == 2 ? 3 : 5;
            float dotR = weight == 1 ? 2.5f : weight == 2 ? 3.5f : 5f;
            int strongGrey = Math.max(0, grey - 51), lightGrey = Math.min(230, grey + 51);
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
                label(c, "DATE", dx, ly - 2 * PX_PER_MM, strongGrey);
                if (cornell) label(c, "TOPIC", x0 + 3 * PX_PER_MM, ly - 2 * PX_PER_MM, strongGrey);
                y0 = hy;
            }

            float ww = x1 - x0, hh = y1 - y0;
            switch (pattern) {
                case "dots": {
                    int nx = (int) (ww / s), ny = (int) (hh / s);
                    if (centreLine && nx % 2 == 1) nx--; // a column of dots under the centre line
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
                    if (centreLine && nx % 2 == 1) nx--; // a grid line under the centre line
                    float ox = x0 + (ww - nx * s) / 2, oy = y0 + (hh - ny * s) / 2;
                    for (int i = 0; i <= nx; i++) c.drawLine(snap(ox + i * s), oy, snap(ox + i * s), oy + ny * s, line);
                    for (int j = 0; j <= ny; j++) c.drawLine(ox, snap(oy + j * s), ox + nx * s, snap(oy + j * s), line);
                    break;
                }
                case "lines": {
                    for (float y = y0 + s; y <= y1 + 0.5f; y += s) c.drawLine(x0, snap(y), x1, snap(y), line);
                    break;
                }
                case "cornell": {
                    // topic band (drawn as the header), a blank cue column on the left (30%), ruled
                    // notes on the right, and a ruled summary across the bottom (about a fifth)
                    float cue = x0 + ww * 0.3f;
                    float sy = y0 + Math.round(hh * 0.78f / s) * s; // the summary rule falls on a line
                    for (float y = y0 + s; y <= y1 + 0.5f; y += s) {
                        if (y < sy - 0.5f) c.drawLine(cue, snap(y), x1, snap(y), line);
                        else if (y > sy + 0.5f) c.drawLine(x0, snap(y), x1, snap(y), line);
                    }
                    c.drawLine(x0, snap(sy), x1, snap(sy), strong);
                    c.drawLine(snap(cue), y0, snap(cue), sy, strong);
                    label(c, "CUES", x0 + 3 * PX_PER_MM, y0 + 6 * PX_PER_MM, strongGrey);
                    label(c, "NOTES", cue + 3 * PX_PER_MM, y0 - 1.5f * PX_PER_MM + Math.min(s, 7.5f * PX_PER_MM), strongGrey);
                    label(c, "SUMMARY", x0 + 3 * PX_PER_MM, sy + Math.min(s, 7.5f * PX_PER_MM) - 1.5f * PX_PER_MM, strongGrey);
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
                case "mandala": {
                    int rings = gi(spec, "rings", 8), slices = gi(spec, "slices", 12);
                    boolean mirror = gb(spec, "mirror", false);
                    float cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, R = Math.min(ww, hh) / 2 - 10;
                    Paint ring = aa(grey, lw), outer = aa(strongGrey, lw + 1);
                    for (int i = 1; i <= rings; i++) c.drawCircle(cx, cy, R * i / rings, i == rings ? outer : ring);
                    for (int k = 0; k < slices; k++) {
                        double a = k * 2 * Math.PI / slices - Math.PI / 2;
                        c.drawLine(cx, cy, cx + R * (float) Math.cos(a), cy + R * (float) Math.sin(a), ring);
                    }
                    if (mirror) {
                        Paint d = dashed(lightGrey, Math.max(2, lw - 1));
                        for (int k = 0; k < slices; k++) {
                            double a = (k + 0.5) * 2 * Math.PI / slices - Math.PI / 2;
                            c.drawLine(cx, cy, cx + R * (float) Math.cos(a), cy + R * (float) Math.sin(a), d);
                        }
                    }
                    Paint dc = new Paint(Paint.ANTI_ALIAS_FLAG);
                    dc.setColor(Color.rgb(strongGrey, strongGrey, strongGrey));
                    c.drawCircle(cx, cy, 8, dc);
                    break;
                }
                case "persp": {
                    int points = gi(spec, "points", 1), rays = gi(spec, "rays", 48);
                    float horizon = gf(spec, "horizon", 45);
                    boolean uprights = gb(spec, "uprights", true);
                    float hy = y0 + hh * horizon / 100, cx = (x0 + x1) / 2;
                    c.save();
                    c.clipRect(x0, y0, x1, y1);
                    c.drawLine(x0, snap(hy), x1, snap(hy), strong);
                    float[][] vps = points == 1 ? new float[][] {{cx, hy}}
                            : points == 2 ? new float[][] {{x0 + 40, hy}, {x1 - 40, hy}}
                            : new float[][] {{x0 + 40, hy}, {x1 - 40, hy}, {cx, horizon < 50 ? y1 - 60 : y0 + 60}};
                    Paint ray = aa(grey, Math.max(2, lw - 1));
                    Paint vp = new Paint(Paint.ANTI_ALIAS_FLAG);
                    vp.setColor(Color.rgb(strongGrey, strongGrey, strongGrey));
                    for (float[] v : vps) {
                        for (int k = 0; k < rays; k++) {
                            double a = k * 2 * Math.PI / rays;
                            c.drawLine(v[0], v[1], v[0] + 4000 * (float) Math.cos(a), v[1] + 4000 * (float) Math.sin(a), ray);
                        }
                        c.drawCircle(v[0], v[1], 10, vp);
                    }
                    if (points == 2 && uprights) {
                        Paint up = linePaint(lightGrey, 2);
                        for (int i = 1; i < 10; i++) c.drawLine(snap(x0 + ww * i / 10), y0, snap(x0 + ww * i / 10), y1, up);
                    }
                    c.restore();
                    break;
                }
                case "callig": {
                    float u = gf(spec, "xHeight", 7) * PX_PER_MM, asc = gf(spec, "rise", 7) * PX_PER_MM, desc = gf(spec, "drop", 7) * PX_PER_MM;
                    float gap = gf(spec, "gap", 5) * PX_PER_MM, slant = gf(spec, "slant", 55), step = gf(spec, "slantEvery", 6) * PX_PER_MM;
                    float lh = asc + u + desc + gap;
                    c.save();
                    c.clipRect(x0, y0, x1, y1);
                    Paint d = dashed(lightGrey, 2);
                    Paint sl = aa(Math.min(235, lightGrey + 20), 2);
                    for (float y = y0 + asc + u + 30; y + desc < y1; y += lh) {
                        c.drawLine(x0, snap(y), x1, snap(y), strong);                // baseline
                        c.drawLine(x0, snap(y - u), x1, snap(y - u), line);          // top of small letters
                        c.drawLine(x0, y - u - asc, x1, y - u - asc, d);             // room above
                        c.drawLine(x0, y + desc, x1, y + desc, d);                   // room below
                        if (slant > 0 && step > 0) {
                            float t = (float) Math.tan((90 - slant) * Math.PI / 180), hgt = u + asc + desc;
                            for (float x = x0 - hgt * Math.abs(t); x < x1 + hgt * Math.abs(t); x += step)
                                c.drawLine(x + (u + asc) * t, y - u - asc, x - desc * t, y + desc, sl);
                        }
                        if (lh <= 0) break;
                    }
                    c.restore();
                    break;
                }
                case "comic": {
                    String layout = gs(spec, "layout", "six");
                    float gut = gf(spec, "gutter", 4) * PX_PER_MM;
                    Paint box = aa(strongGrey, lw + 3);
                    if ("story".equals(layout)) {
                        float fh = hh / 4;
                        for (int i = 0; i < 4; i++) {
                            float y = y0 + i * fh;
                            c.drawRect(x0 + 20, y + 20, x1 - 20, y + 20 + fh * 0.62f, box);
                            for (int k = 1; k <= 3; k++) {
                                float ly2 = y + fh * 0.62f + 20 + k * 9 * PX_PER_MM;
                                c.drawLine(x0 + 20, snap(ly2), x1 - 20, snap(ly2), line);
                            }
                        }
                    } else {
                        // rows: {height share, column widths...}
                        float[][] rows = "four".equals(layout) ? new float[][] {{1, 1, 1}, {1, 1, 1}}
                                : "splash".equals(layout) ? new float[][] {{2.2f, 1}, {1, 1, 1, 1}}
                                : "tiers".equals(layout) ? new float[][] {{1, 1}, {1, 1, 1}, {1, 2, 1}}
                                : new float[][] {{1, 1, 1}, {1, 1, 1}, {1, 1, 1}};
                        float tot = 0;
                        for (float[] r : rows) tot += r[0];
                        float y = y0;
                        for (float[] r : rows) {
                            float rh = (hh - gut * (rows.length - 1)) * r[0] / tot;
                            int n = r.length - 1;
                            float ct = 0;
                            for (int k = 1; k <= n; k++) ct += r[k];
                            float x = x0;
                            for (int k = 1; k <= n; k++) {
                                float cw2 = (ww - gut * (n - 1)) * r[k] / ct;
                                c.drawRect(x, y, x + cw2, y + rh, box);
                                x += cw2 + gut;
                            }
                            y += rh + gut;
                        }
                    }
                    break;
                }
                case "golden": {
                    boolean squares = gb(spec, "squares", true), flip = gb(spec, "flip", false), turn = gb(spec, "turn", false), thirds = gb(spec, "thirds", false);
                    float phi = (1 + (float) Math.sqrt(5)) / 2;
                    float gw = ww, gh = gw * phi;
                    if (gh > hh) {
                        gh = hh;
                        gw = gh / phi;
                    }
                    float rx = x0 + (ww - gw) / 2, ry = y0 + (hh - gh) / 2, rw = gw, rh = gh;
                    c.save();
                    if (flip) c.scale(-1, 1, (x0 + x1) / 2, 0);
                    if (turn) c.scale(1, -1, 0, (y0 + y1) / 2);
                    Paint frame = aa(strongGrey, lw + 1), sq = aa(grey, lw), curve = aa(strongGrey, lw + 2);
                    c.drawRect(rx, ry, rx + rw, ry + rh, frame);
                    // squares come off the top, right, bottom and left in turn; each quarter circle
                    // ends where the next one starts
                    for (int i = 0; i < 12; i++) {
                        int d = i % 4;
                        float q;
                        if (d == 0) {
                            q = rw;
                            if (squares) c.drawLine(rx, ry + q, rx + rw, ry + q, sq);
                            c.drawArc(new RectF(rx - q, ry, rx + q, ry + 2 * q), 270, 90, false, curve);
                            ry += q;
                            rh -= q;
                        } else if (d == 1) {
                            q = rh;
                            if (squares) c.drawLine(rx + rw - q, ry, rx + rw - q, ry + rh, sq);
                            c.drawArc(new RectF(rx + rw - 2 * q, ry - q, rx + rw, ry + q), 0, 90, false, curve);
                            rw -= q;
                        } else if (d == 2) {
                            q = rw;
                            if (squares) c.drawLine(rx, ry + rh - q, rx + rw, ry + rh - q, sq);
                            c.drawArc(new RectF(rx + rw - q, ry + rh - 2 * q, rx + rw + q, ry + rh), 90, 90, false, curve);
                            rh -= q;
                        } else {
                            q = rh;
                            if (squares) c.drawLine(rx + q, ry, rx + q, ry + rh, sq);
                            c.drawArc(new RectF(rx, ry, rx + 2 * q, ry + 2 * q), 180, 90, false, curve);
                            rx += q;
                            rw -= q;
                        }
                    }
                    c.restore();
                    if (thirds) {
                        Paint d = dashed(lightGrey, 2);
                        d.setPathEffect(new DashPathEffect(new float[] {16, 16}, 0));
                        for (int i = 1; i < 3; i++) {
                            c.drawLine(x0 + ww * i / 3, y0, x0 + ww * i / 3, y1, d);
                            c.drawLine(x0, y0 + hh * i / 3, x1, y0 + hh * i / 3, d);
                        }
                    }
                    break;
                }
                default: // blank
                    break;
            }

            if (marginLine) {
                float mx = x0 + gf(spec, "marginLineAt", 25) * PX_PER_MM; // measured from the left edge of the pattern
                c.drawLine(snap(mx), header ? y0 : top, snap(mx), y1, strong);
            }
            // the middle of the pattern (the area inside the margins), which the pattern is centred on
            if (centreLine) c.drawLine(snap((x0 + x1) / 2), header ? y0 : top, snap((x0 + x1) / 2), y1, strong);

            if (!crop && spec.hasKey("outWidth")) {
                // shrink in halves first: one big filtered step skips thin lines unevenly
                int ow = spec.getInt("outWidth"), oh = Math.round(h * ow / (float) w);
                while (bmp.getWidth() / 2 >= ow) {
                    Bitmap half = Bitmap.createScaledBitmap(bmp, bmp.getWidth() / 2, bmp.getHeight() / 2, true);
                    bmp.recycle();
                    bmp = half;
                }
                if (bmp.getWidth() != ow) {
                    Bitmap small = Bitmap.createScaledBitmap(bmp, ow, oh, true);
                    bmp.recycle();
                    bmp = small;
                }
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
