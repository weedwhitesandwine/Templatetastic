# Templatetastic

A template maker for your Supernote: make page templates right on the tablet.

Open it and choose **Write** or **Draw**. Pick a pattern, set it up in real millimetres, choose how dark and how thick the marks are, set the margin on each side, check it at actual size, and save it in MyStyle, where it appears in the tablet's template list. Templates come out at your device's own page size (Manta 1920 × 2560, Nomad 1404 × 1872; both 300 pixels to the inch, so 5mm is 5mm on either).

![Templatetastic](docs/hero.png)

## Write

- **Seven patterns**: dots, lines, grid, isometric dots, music staves, Cornell (cue column and summary) and blank.
- **Spacing in millimetres**, 2 to 25mm in half-millimetre steps, remembered for each pattern.
- **Extras**: a header with a date line, a margin line (set how far in, in millimetres), a centre line.

![Write patterns](docs/write.png)

## Draw

- **Mandala**: 2 to 24 rings, 4 to 36 slices, optional dotted mirror lines.
- **Perspective**: one, two or three point, horizon height, few/some/many guide lines, upright guides for two point.
- **Calligraphy**: Italic, Copperplate and Upright presets; letter height, room above and below, gap between lines, slant angle and slant-line spacing.
- **Comic panels**: classic six, four, splash and strip, three tiers, storyboard; gutter width.
- **Golden spiral**: with or without its squares, flipped, upside down, rule of thirds.
- **Extra**: a header with a date line.

![Draw patterns](docs/draw.png)

## Both

- **Darkness** (light, medium, dark, black) and **thickness** (fine, normal, bold), on the screen's own grey levels.
- **Margins on all four sides**, each in millimetres (0 to 80mm), starting at no margins, with presets for where your toolbar sits (left, right, top or bottom) that keep the pattern clear of the toolbar and the page bar. The presets leave 13mm for the toolbar (measured on the Manta: about 10mm in Notes, a little more in Atelier) and 10mm for the page bar.
- **Live preview** of the whole page, or at actual size.
- **Save button always at the top**, next to the name and folder. Save in MyStyle or any folder inside it (each folder shows as a group in the template list), and make new folders.
- **Built-in names are protected**: a template can't take the name of one of the tablet's own templates. Saving over one of your own asks first, and the replaced template is saved as a new file so the tablet shows the new version straight away (this needs permission to delete files; without it the old file is written over and the tablet may keep showing the old version).

## Install

1. Download `Templatetastic.snplg` from the [latest release](../../releases/latest).
2. Copy it into the `MyStyle` folder on your Supernote (USB, Browse & Access, or your sync service's web page).
3. On the Supernote: Settings → Apps → Plugins → Add Plugin, and pick Templatetastic.
4. Open a note or document and tap the Templatetastic button in the toolbar.

## Settings file

`MyStyle/Plugins/Templatetastic/config.json` holds your last choices and save folder.

## Build

React Native 0.79 with sn-plugin-lib 0.2.3 and a small Java module that draws the page.

```
npm install
bash ./buildPlugin.sh            # build/outputs/Templatetastic.snplg
uv run -q --with pillow==11.3.0 python -I tools/inkhub_images.py OUTDIR   # store pictures
```

`tools/render.py` is a Python copy of the page drawing, used for the store pictures.

## Licence

MIT. Lettering in the header: Jost by indestructible type*, SIL Open Font License 1.1 (`assets/fonts/Jost-OFL.txt`).
