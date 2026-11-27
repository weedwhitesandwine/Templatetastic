/**
 * Templatetastic: make page templates on the tablet. Pick a pattern (dots, lines,
 * grid, isometric dots, music staves, Cornell or blank), its spacing in millimetres,
 * how dark and how heavy the marks are, side margins and extras, then save it as a
 * PNG in MyStyle, where the tablet lists it as a template.
 */
import React, {useCallback, useEffect, useRef, useState} from 'react';
import {Image, NativeModules, PixelRatio, Pressable, ScrollView, StyleSheet, Text, TextInput, View, useWindowDimensions} from 'react-native';
import {PluginManager} from 'sn-plugin-lib';
import {JOST_BOLD, JOST_SEMIBOLD} from './src/fonts';

const N = NativeModules.TemplatetasticNative;
const ROOT = '/storage/emulated/0';
const MYSTYLE = `${ROOT}/MyStyle`;
const DEFAULT_FOLDER = `${MYSTYLE}/My templates`;
const CONFIG = `${MYSTYLE}/Plugins/Templatetastic/config.json`;
const INK = '#000000';

/** Margins in mm: top, bottom, left, right. Measured on the Manta: the toolbar is about
 *  10mm thick and the page bar at the bottom about 9.5mm; each preset leaves those
 *  clear plus a little, and 5mm on the free sides. */
type Margins = {top: number; bottom: number; left: number; right: number};
const PRESETS: [string, Margins][] = [
  ['Toolbar left', {top: 5, bottom: 10, left: 11, right: 5}],
  ['Toolbar right', {top: 5, bottom: 10, left: 5, right: 11}],
  ['Toolbar top', {top: 11, bottom: 10, left: 5, right: 5}],
  ['Toolbar bottom', {top: 5, bottom: 21, left: 5, right: 5}],
  ['No margins', {top: 0, bottom: 0, left: 0, right: 0}],
];
const SIDES: [keyof Margins, string][] = [
  ['top', 'Top'],
  ['bottom', 'Bottom'],
  ['left', 'Left'],
  ['right', 'Right'],
];

type Pattern = 'dots' | 'lines' | 'grid' | 'isodots' | 'music' | 'cornell' | 'blank';
const PATTERNS: {id: Pattern; name: string; spacing: number}[] = [
  {id: 'dots', name: 'Dots', spacing: 5},
  {id: 'lines', name: 'Lines', spacing: 7},
  {id: 'grid', name: 'Grid', spacing: 5},
  {id: 'isodots', name: 'Isometric dots', spacing: 5},
  {id: 'music', name: 'Music staves', spacing: 8},
  {id: 'cornell', name: 'Cornell', spacing: 7},
  {id: 'blank', name: 'Blank', spacing: 5},
];
const SHADES: [string, number][] = [
  ['Light', 187],
  ['Medium', 136],
  ['Dark', 85],
  ['Black', 0],
];

/** The tablet's own templates (English names from the Notes app). A saved
 *  template may not take one of these names. */
const BUILT_IN = [
  '10mm CNT', '10mm grid', '10mm ruled line', '5mm dots', '5mm engineering grid', '5mm grid', '8mm ruled line', '9mm CNT', '9mm ruled line',
  'Arabic lined ruling', 'Black', 'Blank', 'College ruled', 'Daily calendar', 'Four quadrant method', 'Four wire', 'French séyès ruling',
  'Hand sketch diary', 'Letter format', 'List format', 'Meeting notes', '3 by 3 grid', 'Reading note', 'Sheet format', 'Staff', 'Task list',
  'Tian Zige', 'Transparent', 'Weekly calendar', 'White', 'Wide ruled',
];
const norm = (s: string) =>
  s
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/[^a-z0-9]/g, '');
const BUILT_IN_KEYS = new Map(BUILT_IN.map(n => [norm(n), n]));
const BUILT_IN_MSG = 'A built-in template with that name already exists. Please choose another name.';

type Opts = {
  pattern: Pattern;
  spacings: Record<string, number>;
  shade: number;
  weight: number;
  margins: Margins;
  header: boolean;
  marginLine: boolean;
  centreLine: boolean;
};
const DEFAULT_OPTS: Opts = {
  pattern: 'dots',
  spacings: Object.fromEntries(PATTERNS.map(p => [p.id, p.spacing])),
  shade: 136,
  weight: 2,
  margins: PRESETS[0][1],
  header: false,
  marginLine: false,
  centreLine: false,
};
type Config = {folder: string; opts: Opts};

async function grant(): Promise<boolean> {
  // read and write are needed; delete is optional (it lets a replaced file show at once)
  for (const p of ['plugin.permission.FILE:READ', 'plugin.permission.FILE:WRITE', 'plugin.permission.FILE:DELETE']) {
    try {
      if ((await PluginManager.hasPermission(p)) === 1) continue;
      const r = await PluginManager.requestPermission(p, 'Templatetastic saves your templates in MyStyle, and replaces old versions when you save over them.');
      if (r !== 1 && r !== 2 && !p.endsWith('DELETE')) return false;
    } catch {
      /* older firmware has no permission API */
    }
  }
  return true;
}

function shown(path: string): string {
  return path.startsWith(ROOT) ? path.slice(ROOT.length + 1) || 'Tablet' : path;
}

function mm(n: number): string {
  return `${Number.isInteger(n) ? n : n.toFixed(1)}mm`;
}

function autoName(o: Opts): string {
  const p = PATTERNS.find(x => x.id === o.pattern)!;
  const parts = [p.name];
  if (o.pattern !== 'blank') parts.push(mm(o.spacings[o.pattern]));
  if (o.header) parts.push('header');
  if (o.marginLine) parts.push('margin');
  if (o.centreLine) parts.push('centre line');
  return parts.join(' ');
}

// ------------------------------------------------------------------ small parts
function Btn({label, onPress, primary, on, small}: {label: string; onPress: () => void; primary?: boolean; on?: boolean; small?: boolean}) {
  const filled = primary || on;
  return (
    <Pressable onPress={onPress} style={[st.btn, small && st.btnSmall, filled && {backgroundColor: INK}]}>
      <Text style={[st.btnText, small && {fontSize: 19}, filled && {color: '#ffffff'}]}>{label}</Text>
    </Pressable>
  );
}

function Row({label, children}: {label: string; children: React.ReactNode}) {
  return (
    <View style={st.row}>
      <Text style={[st.label, st.optLabel]}>{label}</Text>
      <View style={{flex: 1, flexDirection: 'row', flexWrap: 'wrap'}}>{children}</View>
    </View>
  );
}

// ------------------------------------------------------------------ folder picker (inside MyStyle)
function FolderPicker({start, onPick, onCancel}: {start: string; onPick: (p: string) => void; onCancel: () => void}) {
  const [path, setPath] = useState(start);
  const [folders, setFolders] = useState<string[]>([]);
  const [newName, setNewName] = useState('');
  const [msg, setMsg] = useState('');
  const atTop = path === MYSTYLE;

  const load = useCallback(async (p: string) => {
    setPath(p);
    setMsg('');
    const all: string[] = await N.listFolders(p);
    // plugin and app data folders are not templates
    setFolders(p === MYSTYLE ? all.filter(f => !['Plugins', 'SnDict', 'SnCanvas'].includes(f)) : all);
  }, []);
  useEffect(() => {
    load(start).catch(() => load(MYSTYLE));
  }, [load, start]);

  const up = () => {
    const parent = path.slice(0, path.lastIndexOf('/'));
    load(parent.length <= MYSTYLE.length ? MYSTYLE : parent);
  };
  const create = async () => {
    const n = newName.trim().replace(/[\\/:*?"<>|]/g, '');
    if (!n) return;
    if (await N.makeFolder(`${path}/${n}`)) {
      setNewName('');
      await load(`${path}/${n}`);
    } else setMsg('Could not make that folder.');
  };

  return (
    <View style={st.wrap}>
      <View style={st.bar}>
        <Text style={st.title}>Save templates in…</Text>
        <Btn label="Cancel" onPress={onCancel} />
      </View>
      <Text style={st.path}>{shown(path)}</Text>
      <View style={st.row}>
        {!atTop && <Btn small label="‹ Up" onPress={up} />}
        <Btn small on label="Save here" onPress={() => onPick(path)} />
      </View>
      <Text style={st.p}>Templates must be in MyStyle. A folder inside it shows as its own group in the template list.</Text>
      <ScrollView style={{flex: 1, borderTopWidth: 2, borderColor: INK, marginTop: 6}}>
        {folders.length === 0 && <Text style={[st.p, {marginTop: 14}]}>No folders inside this one.</Text>}
        {folders.map(f => (
          <Pressable key={f} onPress={() => load(`${path}/${f}`)} style={st.folderRow}>
            <Text style={st.folderText}>▸  {f}</Text>
          </Pressable>
        ))}
      </ScrollView>
      <View style={[st.row, {marginTop: 10}]}>
        <TextInput value={newName} onChangeText={setNewName} placeholder="New folder name" placeholderTextColor="#888888" showSoftInputOnFocus style={[st.input, {flex: 1, marginRight: 10}]} />
        <Btn label="Make folder" onPress={create} />
      </View>
      {msg ? <Text style={st.p}>{msg}</Text> : null}
    </View>
  );
}

// ------------------------------------------------------------------ maker
export default function App(): React.JSX.Element {
  const {width} = useWindowDimensions();
  const [screen, setScreen] = useState<'make' | 'folder'>('make');
  const [ready, setReady] = useState(false);
  const [page, setPage] = useState({width: 1920, height: 2560});
  const [cfg, setCfg] = useState<Config>({folder: DEFAULT_FOLDER, opts: DEFAULT_OPTS});
  const [name, setName] = useState('');
  const [nameEdited, setNameEdited] = useState(false);
  const [view, setView] = useState<'page' | 'close'>('page');
  const [preview, setPreview] = useState('');
  const [msg, setMsg] = useState('');
  const [confirm, setConfirm] = useState('');
  const [busy, setBusy] = useState(false);
  const cache = useRef('');
  const nameRef = useRef<TextInput>(null);
  const seq = useRef(0);
  const o = cfg.opts;
  const spacing = o.spacings[o.pattern] ?? 5;

  useEffect(() => {
    (async () => {
      try {
        await N.init(JOST_BOLD, JOST_SEMIBOLD);
        setPage(await N.pageSize());
        cache.current = await N.cacheDir();
        if (!(await grant())) setMsg('Templatetastic needs file access to save templates. Allow it when asked.');
        try {
          const raw = await N.readText(CONFIG);
          if (raw) {
            const c = JSON.parse(raw);
            const opts = {...DEFAULT_OPTS, ...(c.opts || {}), spacings: {...DEFAULT_OPTS.spacings, ...(c.opts?.spacings || {})}};
            opts.margins = {...DEFAULT_OPTS.margins, ...(c.opts?.margins || {})};
            delete (opts as any).margin;
            setCfg({folder: c.folder || DEFAULT_FOLDER, opts});
          }
        } catch {}
        setReady(true);
      } catch (e: any) {
        setMsg(`Could not start: ${e?.message ?? e}`);
      }
    })();
  }, []);

  const saveCfg = (c: Config) => {
    setCfg(c);
    N.writeText(CONFIG, JSON.stringify(c, null, 2)).catch(() => {});
  };
  const set = (p: Partial<Opts>) => saveCfg({...cfg, opts: {...o, ...p}});
  const setMargin = (k: keyof Margins, v: number) => set({margins: {...o.margins, [k]: Math.min(80, Math.max(0, v))}});
  const sameMargins = (m: Margins) => SIDES.every(([k]) => o.margins[k] === m[k]);
  const setSpacing = (v: number) => set({spacings: {...o.spacings, [o.pattern]: Math.min(25, Math.max(2, Math.round(v * 2) / 2))}});

  const spec = () => ({
    width: page.width,
    height: page.height,
    pattern: o.pattern,
    spacing,
    shade: o.shade,
    weight: o.weight,
    marginTop: o.margins.top,
    marginBottom: o.margins.bottom,
    marginLeft: o.margins.left,
    marginRight: o.margins.right,
    header: o.header,
    marginLine: o.marginLine,
    centreLine: o.centreLine,
  });

  const pw = Math.min(Math.round(width * (width > 800 ? 0.36 : 0.4)), 400);
  const ph = Math.round((pw * page.height) / page.width);

  // redraw the preview a moment after the last change
  useEffect(() => {
    if (!ready) return;
    const timer = setTimeout(async () => {
      const n = ++seq.current;
      // own, never-reused names: plugins share one cache folder and the screen keeps pictures by name
      const out = `${cache.current}/templatetastic-${Date.now()}-${n}.png`;
      const px = PixelRatio.get();
      const extra =
        view === 'page'
          ? {outWidth: Math.round(pw * px)}
          : {cropX: Math.round((page.width - pw * px) / 2), cropY: Math.max(0, Math.round(o.margins.top * (300 / 25.4)) - 40), cropW: Math.round(pw * px), cropH: Math.round(ph * px)};
      try {
        await N.render({...spec(), ...extra}, out);
        if (n !== seq.current) return;
        setPreview(old => {
          if (old) N.deleteFile(old).catch(() => {});
          return out;
        });
      } catch (e: any) {
        setMsg(`Preview failed: ${e?.message ?? e}`);
      }
    }, 500);
    return () => clearTimeout(timer);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [ready, cfg.opts, page, view, pw]);

  useEffect(() => {
    if (!nameEdited) setName(autoName(o));
  }, [o, nameEdited]);

  const clean = name.trim().replace(/[\\/:*?"<>|]/g, '') || autoName(o);
  const builtIn = BUILT_IN_KEYS.get(norm(clean));
  const target = `${cfg.folder}/${clean}.png`;

  const save = async (replace = false) => {
    if (busy) return;
    setMsg('');
    if (builtIn) {
      setConfirm('');
      setMsg(BUILT_IN_MSG);
      return;
    }
    if (!replace && (await N.exists(target))) {
      setConfirm(target);
      return;
    }
    setConfirm('');
    setBusy(true);
    try {
      if (!(await grant())) throw new Error('file access was not allowed');
      const r = await N.render(spec(), target);
      setMsg(
        r?.fresh === false
          ? `Saved: ${shown(target)}. The tablet may keep showing the old version: allow Templatetastic to delete files (Settings → Apps → Plugins) so replacing works fully.`
          : `Saved: ${shown(target)}. Pick it from the template list when you make a note or add a page.`,
      );
    } catch (e: any) {
      setMsg(`Could not save: ${e?.message ?? e}`);
    }
    setBusy(false);
  };

  if (screen === 'folder')
    return (
      <FolderPicker
        start={cfg.folder}
        onCancel={() => setScreen('make')}
        onPick={p => {
          saveCfg({...cfg, folder: p});
          setScreen('make');
        }}
      />
    );

  return (
    <View style={st.wrap}>
      <View style={st.bar}>
        <Text style={st.title}>Templatetastic</Text>
        <Btn primary label={busy ? 'Saving…' : 'Save template'} onPress={() => save(false)} />
        <Btn label="Close" onPress={() => PluginManager.closePluginView()} />
      </View>
      <View style={[st.row, {borderBottomWidth: 1, borderColor: '#999999', paddingBottom: 8}]}>
        <Text style={st.label}>Name </Text>
        <TextInput
          ref={nameRef}
          value={name}
          onChangeText={s => {
            setName(s);
            setNameEdited(true);
            setConfirm('');
          }}
          showSoftInputOnFocus
          style={[st.input, {flex: 1, marginRight: 8, minHeight: 48}]}
        />
        <Text style={st.label}>in {shown(cfg.folder)}</Text>
        <Btn small label="Change" onPress={() => setScreen('folder')} />
      </View>
      {builtIn && msg !== BUILT_IN_MSG ? <Text style={[st.p, st.status]}>{BUILT_IN_MSG}</Text> : null}
      {confirm ? (
        <View style={[st.row, st.confirm]}>
          <Text style={[st.p, {flex: 1, marginBottom: 0}]}>A template called “{clean}” already exists in {shown(cfg.folder)}.</Text>
          <Btn small on label="Overwrite it" onPress={() => save(true)} />
          <Btn
            small
            label="Pick a new name"
            onPress={() => {
              setConfirm('');
              nameRef.current?.focus();
            }}
          />
        </View>
      ) : null}
      {msg ? <Text style={[st.p, st.status]}>{msg}</Text> : null}

      <ScrollView style={{flex: 1}} keyboardShouldPersistTaps="handled">
        <View style={{flexDirection: 'row', marginTop: 12}}>
          <View style={{marginRight: 20}}>
            <View style={{width: pw, height: ph, borderWidth: 1, borderColor: INK}}>
              {preview ? <Image source={{uri: `file://${preview}`}} style={{flex: 1}} resizeMode="stretch" fadeDuration={0} /> : <Text style={[st.p, {margin: 12}]}>{ready ? 'Drawing…' : 'Starting…'}</Text>}
            </View>
            <View style={[st.row, {marginTop: 8}]}>
              <Btn small on={view === 'page'} label="Whole page" onPress={() => setView('page')} />
              <Btn small on={view === 'close'} label="Actual size" onPress={() => setView('close')} />
            </View>
          </View>
          <View style={{flex: 1}}>
            <Text style={st.h2}>Pattern</Text>
            <View style={[st.grid, {marginBottom: 10}]}>
              {PATTERNS.map(p => (
                <Btn key={p.id} small on={o.pattern === p.id} label={p.name} onPress={() => set({pattern: p.id})} />
              ))}
            </View>
            {o.pattern !== 'blank' && (
              <>
                <Text style={st.h2}>{o.pattern === 'music' ? 'Staff height' : 'Spacing'}</Text>
                <View style={[st.row, {marginBottom: 12}]}>
                  <Btn small label="−" onPress={() => setSpacing(spacing - 0.5)} />
                  <Text style={[st.h2, {marginBottom: 0, marginTop: 0, minWidth: 110, textAlign: 'center'}]}>{mm(spacing)}</Text>
                  <Btn small label="+" onPress={() => setSpacing(spacing + 0.5)} />
                </View>
              </>
            )}
            <Text style={st.small}>Spacing is real size: the Manta and the Nomad both have 300 pixels to the inch.</Text>
          </View>
        </View>

        <View style={{marginTop: 14, borderTopWidth: 2, borderColor: INK, paddingTop: 12}}>
          <Row label="Darkness">
            {SHADES.map(([n, g]) => (
              <Btn key={n} small on={o.shade === g} label={n} onPress={() => set({shade: g})} />
            ))}
          </Row>
          <Row label="Thickness">
            <Btn small on={o.weight === 1} label="Fine" onPress={() => set({weight: 1})} />
            <Btn small on={o.weight === 2} label="Normal" onPress={() => set({weight: 2})} />
            <Btn small on={o.weight === 3} label="Bold" onPress={() => set({weight: 3})} />
          </Row>
          <Row label="Margins">
            {PRESETS.map(([n, m]) => (
              <Btn key={n} small on={sameMargins(m)} label={n} onPress={() => set({margins: m})} />
            ))}
          </Row>
          <View style={[st.grid, {marginLeft: 150, marginBottom: 4}]}>
            {SIDES.map(([k, n]) => (
              <View key={k} style={[st.row, {width: '50%', marginBottom: 4}]}>
                <Text style={[st.label, {width: 80, marginBottom: 0}]}>{n}</Text>
                <Btn small label="−" onPress={() => setMargin(k, o.margins[k] - 1)} />
                <Text style={[st.label, {minWidth: 76, textAlign: 'center', marginBottom: 0, marginRight: 8}]}>{mm(o.margins[k])}</Text>
                <Btn small label="+" onPress={() => setMargin(k, o.margins[k] + 1)} />
              </View>
            ))}
          </View>
          <Row label="Extras">
            <Btn small on={o.header} label="Header with date" onPress={() => set({header: !o.header})} />
            <Btn small on={o.marginLine} label="Margin line" onPress={() => set({marginLine: !o.marginLine})} />
            <Btn small on={o.centreLine} label="Centre line" onPress={() => set({centreLine: !o.centreLine})} />
          </Row>
          <Text style={st.small}>Pick where your toolbar is to keep the pattern clear of it and of the page bar, then fine-tune any side.</Text>
        </View>
        <View style={{height: 40}} />
      </ScrollView>
    </View>
  );
}

const st = StyleSheet.create({
  wrap: {flex: 1, backgroundColor: '#ffffff', paddingHorizontal: 28, paddingTop: 24, paddingBottom: 16},
  bar: {flexDirection: 'row', alignItems: 'center', marginBottom: 16},
  title: {fontSize: 34, fontWeight: '700', color: INK, flex: 1},
  h2: {fontSize: 24, fontWeight: '700', color: INK, marginBottom: 8, marginTop: 6},
  p: {fontSize: 21, color: INK, marginBottom: 10},
  small: {fontSize: 17, color: INK},
  path: {fontSize: 24, fontWeight: '600', color: INK, marginBottom: 10},
  label: {fontSize: 20, color: INK, fontWeight: '600', marginBottom: 4, marginRight: 8},
  optLabel: {width: 150, marginBottom: 0},
  input: {minHeight: 56, fontSize: 22, borderWidth: 2, borderColor: INK, borderRadius: 10, paddingHorizontal: 12, color: INK},
  row: {flexDirection: 'row', alignItems: 'center', flexWrap: 'wrap', marginBottom: 8},
  grid: {flexDirection: 'row', flexWrap: 'wrap'},
  btn: {borderWidth: 2, borderColor: INK, borderRadius: 10, paddingHorizontal: 18, paddingVertical: 10, marginLeft: 10, minHeight: 52, justifyContent: 'center'},
  btnSmall: {paddingHorizontal: 12, paddingVertical: 6, minHeight: 44, marginLeft: 0, marginRight: 8, marginBottom: 6},
  btnText: {fontSize: 21, color: INK, fontWeight: '600'},
  folderRow: {minHeight: 64, justifyContent: 'center', borderBottomWidth: 1, borderColor: '#bbbbbb'},
  folderText: {fontSize: 23, color: INK},
  confirm: {borderWidth: 2, borderColor: INK, borderRadius: 10, padding: 8, marginTop: 8},
  status: {marginTop: 8, marginBottom: 0},
});
