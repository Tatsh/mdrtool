/**
 * Support-function detection and the v2 payload layouts of each feature, ported from
 * `mdrtool.features` and `mdrtool.constants`. The RFCOMM service and the GATT service used here
 * both select the v2 table set.
 */
import { byte } from './protocol.ts';
import type { Session } from './session.ts';

export interface Info {
  color: number;
  firmware: string;
  model: string;
  protocol: string;
  series: string;
  t1: Set<number>;
  t2: Set<number>;
}

export const SERIES: Record<number, string> = {
  0x00: 'None',
  0x10: 'Extra Bass',
  0x11: 'ULT Power Sound',
  0x20: 'h.ear',
  0x30: 'Premium',
  0x40: 'Sports',
  0x50: 'Casual',
  0x60: 'LinkBuds',
  0x70: 'Neckband',
  0x80: 'LinkPod',
  0x90: 'Gaming',
};
export const CODECS: Record<number, string> = {
  0x00: 'Unsettled',
  0x01: 'SBC',
  0x02: 'AAC',
  0x10: 'LDAC',
  0x20: 'aptX',
  0x21: 'aptX HD',
  0x30: 'LC3',
  0xff: 'Other',
};
export const CHARGING: Record<number, string> = {
  0x00: 'not charging',
  0x01: 'charging',
  0x02: 'unknown',
  0x03: 'charged',
};
export const UPSCALING: Record<number, string> = {
  0x00: 'DSEE HX',
  0x01: 'DSEE',
  0x02: 'DSEE HX AI',
  0x03: 'DSEE Ultimate',
};
export const UPSCALING_STATUS: Record<number, string> = {
  0x00: 'off',
  0x01: 'active',
  0x02: 'unavailable',
};
export const APO: Record<number, string> = {
  0x00: '5 minutes',
  0x01: '30 minutes',
  0x02: '60 minutes',
  0x03: '180 minutes',
  0x04: '15 minutes',
  0x10: 'When removed',
  0x11: 'Off',
};
export const LANGUAGES: Record<number, string> = {
  0x00: 'Undefined',
  0x01: 'English',
  0x02: 'French',
  0x03: 'German',
  0x04: 'Spanish',
  0x05: 'Italian',
  0x06: 'Portuguese',
  0x07: 'Dutch',
  0x08: 'Swedish',
  0x09: 'Finnish',
  0x0a: 'Russian',
  0x0b: 'Japanese',
  0x0c: 'Simplified Chinese',
  0x0d: 'Brazilian Portuguese',
  0x0e: 'Traditional Chinese',
  0x0f: 'Korean',
  0x10: 'Turkish',
  0xf0: 'Chinese',
};
export const EQ_PRESETS: Record<number, string> = {
  0x00: 'Off',
  0x01: 'Rock',
  0x02: 'Pop',
  0x03: 'Jazz',
  0x04: 'Dance',
  0x05: 'EDM',
  0x06: 'R&B/Hip-Hop',
  0x07: 'Acoustic',
  0x10: 'Bright',
  0x11: 'Excited',
  0x12: 'Mellow',
  0x13: 'Relaxed',
  0x14: 'Vocal',
  0x15: 'Treble Boost',
  0x16: 'Bass Boost',
  0x17: 'Speech',
  0x20: 'Gaming',
  0x21: 'FPS 1',
  0x22: 'FPS 2',
  0x23: 'FPS 3',
  0x30: 'Heavy',
  0x31: 'Clear',
  0x32: 'Hard',
  0x33: 'Soft',
  0xa0: 'Custom',
  0xa1: 'User setting 1',
  0xa2: 'User setting 2',
  0xa3: 'User setting 3',
  0xa4: 'User setting 4',
  0xa5: 'User setting 5',
  0xff: 'Unspecified',
};
export const KEY_PRESETS: Record<number, string> = {
  0x00: 'Ambient sound control',
  0x10: 'Volume control',
  0x20: 'Playback control',
  0x21: 'Track control',
  0x22: 'Playback control (voice assistant limitation)',
  0x30: 'Voice recognition',
  0x31: 'Google Assistant',
  0x32: 'Amazon Alexa',
  0x33: 'Tencent Xiaowei',
  0x34: 'Sony voice assistant',
  0x35: 'Ambient sound control and Quick Access',
  0x36: 'Quick Access',
  0x37: 'Tencent Xiaowei Q MSC',
  0x38: 'Microsoft Teams',
  0x45: 'Ambient sound control (microphone)',
  0x46: 'Listening mode and Quick Access',
  0x47: 'Ambient sound control and listening mode',
  0x70: 'Chat mix',
  0x71: 'Custom 1',
  0x72: 'Custom 2',
  0xff: 'No function',
};
export const KEYS: Record<number, string> = {
  0x00: 'Left',
  0x01: 'Right',
  0x02: 'Custom',
  0x03: 'C',
  0x04: 'NC/AMB',
};

export function name(table: Record<number, string>, value: number): string {
  return table[value] ?? `0x${value.toString(16).padStart(2, '0')}`;
}

export function s8(b: number): number {
  return b > 127 ? b - 256 : b;
}

function text(rx: Uint8Array, at: number): string {
  return new TextDecoder().decode(rx.slice(at + 1, at + 1 + (rx[at] ?? 0)));
}

function functions(rx: Uint8Array): Set<number> {
  const out = new Set<number>();
  for (let i = 0; i < (rx[2] ?? 0) && 3 + 2 * i < rx.length; i++) {
    out.add(byte(rx, 3 + 2 * i));
  }
  return out;
}

export async function modelName(s: Session): Promise<string> {
  return text(await s.request(1, [0x04, 0x01]), 2);
}

const BD_ADDRESS = /^([0-9A-F]{2}:){5}[0-9A-F]{2}$/i;

/**
 * The headphones BD address from the BLE_SETUP capability (`11 | 04 | address[17] | hash[8]`), or
 * `null` when the device does not announce BLE_SETUP (table 1 function `14`).
 */
export async function deviceAddress(s: Session): Promise<string | null> {
  if (!functions(await s.request(1, [0x06, 0x00])).has(0x14)) {
    return null;
  }
  const address = new TextDecoder().decode((await s.request(1, [0x10, 0x04])).slice(2, 19));
  return BD_ADDRESS.test(address) ? address.toUpperCase() : null;
}

/** Run the documented connect sequence and read the support-function lists. */
export async function probe(s: Session): Promise<Info> {
  const proto = await s.request(1, [0x00, 0x00]);
  if (proto.length !== 8) {
    throw new Error('The device uses protocol v1. This app supports only v2.');
  }
  const model = await modelName(s);
  const firmware = text(await s.request(1, [0x04, 0x02]), 2);
  const series = await s.request(1, [0x04, 0x03]);
  const t1 = proto[6] === 0 ? functions(await s.request(1, [0x06, 0x00])) : new Set<number>();
  const t2 = proto[7] === 0 ? functions(await s.request(2, [0x06, 0x00])) : new Set<number>();
  return {
    color: byte(series, 3),
    firmware,
    model,
    protocol: Array.from(proto.slice(2, 6), (b) => b.toString(16).padStart(2, '0')).join(''),
    series: name(SERIES, byte(series, 2)),
    t1,
    t2,
  };
}

function pick(fns: Set<number>, table: [number, number][]): number | undefined {
  return table.find(([fn]) => fns.has(fn))?.[1];
}

/** Battery inquired types to read: single, left and right, and case. */
export function batteryTypes(info: Info): number[] {
  return [
    pick(info.t1, [
      [0x28, 0x08],
      [0x20, 0x00],
    ]),
    pick(info.t1, [
      [0x29, 0x09],
      [0x21, 0x01],
    ]),
    pick(info.t1, [
      [0x2a, 0x0a],
      [0x22, 0x02],
    ]),
  ].filter((t) => t !== undefined);
}

// The NC/ASM inquired type follows from the announced function byte (61 to 6D, except 69).
const NCASM_TYPE: [number, number][] = [
  [0x6d, 0x19],
  [0x6c, 0x18],
  [0x6b, 0x17],
  [0x6a, 0x16],
  [0x68, 0x15],
  [0x65, 0x14],
  [0x64, 0x13],
  [0x63, 0x12],
  [0x62, 0x11],
  [0x67, 0x22],
  [0x66, 0x21],
  [0x61, 0x01],
];
export type NCASMField =
  'asm' | 'asm_mode' | 'level' | 'mode' | 'na_sensitivity' | 'nc' | 'nc_value' | 'noise_adaptive';

export const NCASM_FIELDS: Record<number, NCASMField[]> = {
  0x01: ['nc'],
  0x11: ['nc', 'asm_mode', 'asm'],
  0x12: ['nc_value', 'asm_mode', 'asm'],
  0x13: ['nc', 'asm_mode', 'level'],
  0x14: ['nc_value', 'asm_mode', 'level'],
  0x15: ['mode', 'nc_value', 'asm_mode', 'level'],
  0x16: ['mode', 'nc_value', 'asm_mode', 'level'],
  0x17: ['mode', 'asm_mode', 'level'],
  0x18: ['mode', 'asm_mode', 'level'],
  0x19: ['mode', 'asm_mode', 'level', 'noise_adaptive', 'na_sensitivity'],
  0x21: ['asm_mode', 'asm'],
  0x22: ['asm_mode', 'level'],
};

export function ncasmType(info: Info): number | undefined {
  return pick(info.t1, NCASM_TYPE);
}

export type NCMode = 'ambient' | 'nc' | 'ncss' | 'off';

export interface NCASM {
  fields: Record<string, number>;
  mode: NCMode;
}

export function ncasmModes(type: number): NCMode[] {
  if (type === 0x01) {
    return ['off', 'nc'];
  }
  if (type === 0x21 || type === 0x22) {
    return ['off', 'ambient'];
  }
  return type === 0x18 ? ['off', 'nc', 'ncss', 'ambient'] : ['off', 'nc', 'ambient'];
}

/** Selectable noise-cancelling values per NC/ASM type, from the function names. */
export function ncValues(type: number): number[] {
  if (type === 0x15) {
    return [0x02, 0x03];
  }
  return [0x12, 0x14, 0x16].includes(type) ? [0x01, 0x02] : [];
}

export const NC_VALUES: Record<number, string> = {
  0x01: 'Single',
  0x02: 'Dual',
  0x03: 'Auto',
  0x04: 'Auto (single)',
  0x05: 'Auto (dual)',
};

export function parseNCASM(rx: Uint8Array): NCASM | undefined {
  const names = rx.length > 1 ? NCASM_FIELDS[byte(rx, 1)] : undefined;
  if (!names || rx.length !== 4 + names.length) {
    return undefined;
  }
  const f: Record<string, number> = Object.fromEntries(names.map((n, i) => [n, byte(rx, 4 + i)]));
  let mode: NCMode = 'ambient';
  if (!rx[3]) {
    mode = 'off';
  } else if (f.mode !== undefined) {
    mode = (['nc', 'ambient', 'ncss'] as const)[f.mode] ?? 'nc';
  } else if ('nc' in f) {
    mode = f.nc ? 'nc' : 'ambient';
  } else if ('nc_value' in f) {
    mode = f.nc_value ? 'nc' : 'ambient';
  }
  if (rx[1] === 0x01 && mode === 'ambient') {
    mode = 'off';
  }
  if (mode === 'ambient' && 'asm' in f && !f.asm) {
    mode = 'off';
  }
  return { fields: f, mode };
}

export function buildNCASM(type: number, mode: NCMode, f: Record<string, number>): number[] {
  const names = NCASM_FIELDS[type];
  if (!names) {
    throw new Error(`NC/ASM type ${type} is unknown.`);
  }
  const v: Record<NCASMField, number> = {
    asm: Number(mode === 'ambient'),
    asm_mode: f.asm_mode ?? 0,
    level: f.level ?? 0,
    mode: { ambient: 1, nc: 0, ncss: 2, off: f.mode ?? 0 }[mode],
    na_sensitivity: f.na_sensitivity ?? 0,
    nc: Number(mode === 'nc'),
    nc_value: mode === 'nc' ? (f.nc_value ?? 0) || (ncValues(type)[0] ?? 0) || 0x02 : 0,
    noise_adaptive: f.noise_adaptive ?? 0,
  };
  return [0x68, type, 0x01, Number(mode !== 'off'), ...names.map((k) => v[k])];
}

export interface LevelRange {
  max: number;
  min: number;
  step: number;
}

/** Ambient level ranges per ASM mode, from capability `61 | type | n | (mode | min | max | step) × n`. */
export function parseNCASMCaps(rx: Uint8Array | undefined): Record<number, LevelRange> {
  const out: Record<number, LevelRange> = {};
  const count = rx?.[2];
  if (count !== undefined && rx?.length === 3 + 4 * count) {
    for (let i = 3; i < rx.length; i += 4) {
      out[byte(rx, i)] = {
        max: byte(rx, i + 2),
        min: byte(rx, i + 1),
        step: byte(rx, i + 3) || 1,
      };
    }
  }
  return out;
}

export function eqType(info: Info): number | undefined {
  return pick(info.t1, [
    [0x5c, 0x05],
    [0x53, 0x03],
    [0x57, 0x04],
    [0x50, 0x00],
    [0x52, 0x02],
    [0x55, 0x31],
  ]);
}

export interface EQCaps {
  bands: number;
  presets: { id: number; label: string }[];
  steps: number;
}

function eqPresets(rx: Uint8Array, at: number): EQCaps['presets'] | undefined {
  if (at >= rx.length) {
    return undefined;
  }
  const out: EQCaps['presets'] = [];
  let i = at;
  for (let n = 0; n < byte(rx, at); n++) {
    if (i + 2 >= rx.length) {
      return undefined;
    }
    const len = byte(rx, i + 2);
    if (len > 0x80 || i + 3 + len > rx.length) {
      return undefined;
    }
    const label = new TextDecoder().decode(rx.slice(i + 3, i + 3 + len));
    const id = byte(rx, i + 1);
    out.push({ id, label: label || name(EQ_PRESETS, id) });
    i += 2 + len;
  }
  return out;
}

export function parseEQCaps(rx: Uint8Array | undefined): EQCaps | undefined {
  if (!rx || rx.length < 4) {
    return undefined;
  }
  // Some ULT devices include the ULT2 step byte even when the reply is tagged type 00.
  const presets =
    rx[1] === 0x31
      ? []
      : ((rx[1] === 0x03 ? undefined : eqPresets(rx, 4)) ?? eqPresets(rx, 5) ?? []);
  return { bands: byte(rx, 2), presets, steps: byte(rx, 3) };
}

export interface EQParam {
  levels: number[];
  preset?: number;
  ult?: number;
}

export function parseEQParam(rx: Uint8Array | undefined): EQParam | undefined {
  if (!rx || rx.length < 3) {
    return undefined;
  }
  if (rx[1] === 0x31) {
    return { levels: Array.from(rx.slice(3, 3 + byte(rx, 2))) };
  }
  // Some ULT devices send the ULT layout even when the reply is tagged type 00.
  const ult = rx.length > 4 && rx.length === 5 + byte(rx, 4) && rx.length !== 4 + byte(rx, 3);
  if (rx[1] === 0x03 || rx[1] === 0x05 || ult) {
    return { levels: Array.from(rx.slice(5, 5 + (rx[4] ?? 0))), preset: rx[2], ult: rx[3] };
  }
  return { levels: Array.from(rx.slice(4, 4 + (rx[3] ?? 0))), preset: rx[2] };
}

export function parseEQBands(rx: Uint8Array | undefined): string[] {
  const out: string[] = [];
  const count = rx?.[2] ?? 0;
  for (let i = 3; rx && i < 3 + 3 * count && i + 2 < rx.length; i += 3) {
    const value = (byte(rx, i + 1) << 8) | byte(rx, i + 2);
    const unit = rx[i] === 0x02 || rx[i] === 0x22 ? 'kHz' : 'Hz';
    out.push(rx[i] === 0x10 && value === 1 ? 'Clear Bass' : `${value} ${unit}`);
  }
  return out;
}

export function buildEQ(type: number, p: EQParam, wire: number[] | null): number[] {
  const tail = wire ? [wire.length, ...wire] : [0x00];
  if (type === 0x31) {
    return [0x58, 0x31, ...tail];
  }
  if (p.ult !== undefined) {
    return [0x58, type, p.preset ?? 0xa0, p.ult, ...tail];
  }
  return [0x58, type, p.preset ?? 0xa0, ...tail];
}

export interface Option {
  label: string;
  value: number[];
}

export interface Toggle {
  fn: number[];
  id: string;
  label: string;
  options: Option[];
  prefix: [number, number];
  table: number;
}

const ON_OFF: Option[] = [
  { label: 'On', value: [0x00] },
  { label: 'Off', value: [0x01] },
];

/** Settings read with `GET_PARAM` and written with `SET_PARAM` that take one fixed value. */
export const TOGGLES: Toggle[] = [
  {
    fn: [0x26],
    id: 'power-saving',
    label: 'Power saving mode',
    options: ON_OFF,
    prefix: [0x28, 0x06],
    table: 1,
  },
  {
    fn: [0x2b],
    id: 'battery-safe-mode',
    label: 'Battery safe mode',
    options: [
      { label: 'On', value: [0x00, 0x00] },
      { label: 'Off', value: [0x01, 0x00] },
      { label: 'Stop effect', value: [0x00, 0x01] },
    ],
    prefix: [0x28, 0x0b],
    table: 1,
  },
  {
    fn: [0x2c],
    id: 'caring-charge',
    label: 'Caring charge',
    options: ON_OFF,
    prefix: [0x28, 0x0c],
    table: 1,
  },
  {
    fn: [0x2d],
    id: 'bt-standby',
    label: 'Bluetooth standby',
    options: ON_OFF,
    prefix: [0x28, 0x0d],
    table: 1,
  },
  { fn: [0x2e], id: 'stamina', label: 'Stamina', options: ON_OFF, prefix: [0x28, 0x0e], table: 1 },
  {
    fn: [0x2f],
    id: 'touch-backlight-auto-off',
    label: 'Touch panel backlight auto off',
    options: ON_OFF,
    prefix: [0x28, 0x0f],
    table: 1,
  },
  {
    fn: [0xe1, 0xe3],
    id: 'connection-priority',
    label: 'Connection priority',
    options: [
      { label: 'Sound quality', value: [0x00] },
      { label: 'Stable connection', value: [0x01] },
    ],
    prefix: [0xe8, 0x00],
    table: 1,
  },
  {
    fn: [0xe2, 0xed],
    id: 'dsee',
    label: 'DSEE',
    options: [
      { label: 'Auto', value: [0x01] },
      { label: 'Off', value: [0x00] },
    ],
    prefix: [0xe8, 0x01],
    table: 1,
  },
  {
    fn: [0xf0],
    id: 'vibrator',
    label: 'Vibrator',
    options: ON_OFF,
    prefix: [0xf8, 0x00],
    table: 1,
  },
  {
    fn: [0xf1],
    id: 'pause-when-removed',
    label: 'Pause when removed',
    options: ON_OFF,
    prefix: [0xf8, 0x01],
    table: 1,
  },
  {
    fn: [0xf4],
    id: 'voice-assistant',
    label: 'Voice assistant',
    options: [
      { label: 'Voice recognition', value: [0x30] },
      { label: 'Google Assistant', value: [0x31] },
      { label: 'Amazon Alexa', value: [0x32] },
      { label: 'Tencent Xiaowei', value: [0x33] },
      { label: 'Sony voice assistant', value: [0x34] },
      { label: 'No function', value: [0xff] },
    ],
    prefix: [0xf8, 0x04],
    table: 1,
  },
  {
    fn: [0xf5],
    id: 'wake-word',
    label: 'Wake word',
    options: ON_OFF,
    prefix: [0xf8, 0x05],
    table: 1,
  },
  {
    fn: [0xfa],
    id: 'adaptive-volume',
    label: 'Adaptive volume control',
    options: ON_OFF,
    prefix: [0xf8, 0x0a],
    table: 1,
  },
  {
    fn: [0xff],
    id: 'head-gestures',
    label: 'Head gestures',
    options: ON_OFF,
    prefix: [0xf8, 0x0f],
    table: 1,
  },
  {
    fn: [0x20],
    id: 'auto-standby',
    label: 'Auto standby',
    options: ON_OFF,
    prefix: [0x28, 0x00],
    table: 2,
  },
  {
    fn: [0x22],
    id: 'caring-charge-threshold',
    label: 'Caring charge with threshold',
    options: ON_OFF,
    prefix: [0x28, 0x01],
    table: 2,
  },
  {
    fn: [0x34],
    id: 'music-hand-over',
    label: 'Music hand-over',
    options: ON_OFF,
    prefix: [0x38, 0x03],
    table: 2,
  },
];

export function toggles(info: Info): Toggle[] {
  return TOGGLES.filter((t) => t.fn.some((f) => (t.table === 1 ? info.t1 : info.t2).has(f)));
}

export function stcType(info: Info): number | undefined {
  return pick(info.t1, [
    [0xfc, 0x0c],
    [0xf2, 0x02],
  ]);
}

export function apoType(info: Info): number | undefined {
  return pick(info.t1, [
    [0x25, 0x05],
    [0x24, 0x04],
  ]);
}

export interface VoiceGuidance {
  language: boolean;
  type: number;
  volume?: number;
}

export function voiceGuidance(info: Info): VoiceGuidance | undefined {
  const type = pick(info.t2, [
    [0x44, 0x02],
    [0x42, 0x01],
    [0x41, 0x01],
    [0x40, 0x00],
    [0x45, 0x03],
  ]);
  const volume = pick(info.t2, [
    [0x43, 0x21],
    [0x42, 0x20],
  ]);
  if (type === undefined && volume === undefined) {
    return undefined;
  }
  return { language: type === 0x01 || type === 0x02, type: type ?? -1, volume };
}

export function multipointType(info: Info): number | undefined {
  return pick(info.t2, [
    [0x35, 0x04],
    [0x36, 0x04],
    [0x32, 0x02],
    [0x33, 0x02],
    [0x30, 0x00],
  ]);
}

export interface PairedDevice {
  address: string;
  connected: number;
  name: string;
}

export function parsePeriList(rx: Uint8Array | undefined): PairedDevice[] {
  if (!rx || rx.length < 3) {
    return [];
  }
  const cod = rx[1] === 0x02 || rx[1] === 0x04;
  const out: PairedDevice[] = [];
  let i = 3;
  for (let n = 0; n < byte(rx, 2) && i + 18 < rx.length; n++) {
    const address = new TextDecoder().decode(rx.slice(i, i + 17));
    const connected = byte(rx, i + 17);
    i += 18 + (cod ? 3 : 0);
    out.push({ address, connected, name: text(rx, i) });
    // A missing name length places `i` past the end, which ends the loop.
    i += 1 + (rx[i] ?? 0);
  }
  return out;
}

export interface KeyCaps {
  key: number;
  presets: number[];
}

/** Assignable keys and the presets each accepts, from capability `F1 | 03 | count | key × count`. */
export function parseKeyCaps(rx: Uint8Array | undefined): KeyCaps[] {
  const out: KeyCaps[] = [];
  if (!rx || rx.length < 3) {
    return out;
  }
  let i = 3;
  for (let k = 0; k < byte(rx, 2) && i + 3 < rx.length; k++) {
    const caps: KeyCaps = { key: byte(rx, i), presets: [] };
    const count = byte(rx, i + 3);
    i += 4;
    for (let p = 0; p < count && i + 2 < rx.length; p++) {
      caps.presets.push(byte(rx, i));
      const fixed = byte(rx, i + 1);
      const selectable = byte(rx, i + 2);
      i += 3 + 2 * fixed;
      for (let s = 0; s < selectable; s++) {
        // A missing length places `i` past the end, which ends both loops.
        i += 3 + (rx[i + 2] ?? 0);
      }
    }
    out.push(caps);
  }
  return out;
}
