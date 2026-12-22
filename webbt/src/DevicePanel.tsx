import { useEffect, useState, useSyncExternalStore, type ReactNode } from 'react';
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  FormControlLabel,
  LinearProgress,
  List,
  ListItem,
  ListItemText,
  Slider,
  Stack,
  Switch,
  ToggleButton,
  ToggleButtonGroup,
  Typography,
} from '@mui/material';
import {
  APO,
  CHARGING,
  CODECS,
  KEYS,
  KEY_PRESETS,
  LANGUAGES,
  NC_VALUES,
  UPSCALING,
  UPSCALING_STATUS,
  apoType,
  batteryTypes,
  buildEQ,
  buildNCASM,
  eqType,
  multipointType,
  name,
  ncValues,
  ncasmModes,
  ncasmType,
  parseEQBands,
  parseEQCaps,
  parseEQParam,
  parseKeyCaps,
  parseNCASM,
  parseNCASMCaps,
  parsePeriList,
  probe,
  s8,
  stcType,
  toggles,
  voiceGuidance,
  type Info,
  type NCMode,
  type Toggle,
  type VoiceGuidance,
} from './features.ts';
import { byte } from './protocol.ts';
import type { Session } from './session.ts';

type Run = (action: () => Promise<unknown>) => void;

interface Props {
  onClose: () => void;
  onForget: () => void;
  onError: (message: string) => void;
  onReconnect: () => void;
  session: Session;
}

/** GET requests that fill the reply store for every feature the device announces. */
function initialRequests(info: Info): [number, number[]][] {
  const out: [number, number[]][] = batteryTypes(info).map((t) => [1, [0x22, t]]);
  if (info.t1.has(0x12)) {
    out.push([1, [0x12, 0x02]]);
  }
  if (info.t1.has(0x13)) {
    out.push([1, [0x12, 0x03]]);
  }
  const nc = ncasmType(info);
  if (nc !== undefined) {
    if (nc >= 0x13 && nc !== 0x21) {
      out.push([1, [0x60, nc]]);
    }
    out.push([1, [0x66, nc]]);
  }
  const eq = eqType(info);
  if (eq !== undefined) {
    out.push([1, [0x50, eq, 0x01]], [1, [0x56, eq]], [1, [0x5a, eq]]);
  }
  if (info.t1.has(0x51)) {
    out.push([1, [0x50, 0x01, 0x01]], [1, [0x56, 0x01]]);
  }
  const stc = stcType(info);
  if (stc !== undefined) {
    out.push([1, [0xf6, stc]], [1, [0xfa, stc]]);
  }
  if (info.t1.has(0xf3)) {
    out.push([1, [0xf0, 0x03]], [1, [0xf6, 0x03]]);
  }
  const vg = voiceGuidance(info);
  if (vg && vg.type >= 0) {
    out.push([2, [0x46, vg.type]]);
  }
  if (vg?.volume !== undefined) {
    out.push([2, [0x46, vg.volume]]);
  }
  const apo = apoType(info);
  if (apo !== undefined) {
    out.push([1, [0x20, apo]], [1, [0x26, apo]]);
  }
  const mp = multipointType(info);
  if (mp !== undefined) {
    out.push([2, [0x36, mp]]);
  }
  for (const t of toggles(info)) {
    out.push([t.table, [t.prefix[0] - 2, t.prefix[1]]]);
  }
  return out;
}

function Section({ children, title }: { children: ReactNode; title: string }) {
  return (
    <Card variant="outlined">
      <CardContent>
        <Typography gutterBottom variant="h6">
          {title}
        </Typography>
        <Stack spacing={2}>{children}</Stack>
      </CardContent>
    </Card>
  );
}

function OnOff(props: { checked: boolean; label: string; onChange: (on: boolean) => void }) {
  return (
    <FormControlLabel
      control={
        <Switch checked={props.checked} onChange={(e) => props.onChange(e.target.checked)} />
      }
      label={props.label}
    />
  );
}

function Choice(props: {
  label: string;
  onChange: (value: number) => void;
  options: [number, string][];
  value: number | undefined;
}) {
  return (
    <Box>
      <Typography gutterBottom variant="body2">
        {props.label}
      </Typography>
      <ToggleButtonGroup
        exclusive
        onChange={(_, v: number | null) => v !== null && props.onChange(v)}
        size="small"
        sx={{ flexWrap: 'wrap' }}
        value={props.value ?? null}
      >
        {props.options.map(([v, label]) => (
          <ToggleButton key={v} value={v}>
            {label}
          </ToggleButton>
        ))}
      </ToggleButtonGroup>
    </Box>
  );
}

function Status({ info, s }: { info: Info; s: Session }) {
  const battery = batteryTypes(info).map((t) => s.get(1, 0x22, t));
  const codec = s.get(1, 0x12, 0x02);
  const dsee = s.get(1, 0x12, 0x03);
  const level = (lv: number, ch: number) => `${lv}% (${name(CHARGING, ch)})`;
  const chips: string[] = [];
  for (const rx of battery) {
    if (!rx) {
      continue;
    }
    const side = byte(rx, 1) & 0x07;
    if (side === 0x01) {
      chips.push(
        `Left ${level(byte(rx, 2), byte(rx, 3))}`,
        `Right ${level(byte(rx, 4), byte(rx, 5))}`,
      );
    } else {
      chips.push(`${side === 0x02 ? 'Case' : 'Battery'} ${level(byte(rx, 2), byte(rx, 3))}`);
    }
  }
  if (codec) {
    chips.push(`Codec ${name(CODECS, byte(codec, 2))}`);
  }
  if (dsee) {
    chips.push(`${name(UPSCALING, byte(dsee, 2))} ${name(UPSCALING_STATUS, byte(dsee, 3))}`);
  }
  return (
    <Section title={info.model || 'Headphones'}>
      <Typography color="text.secondary" variant="body2">
        Firmware {info.firmware} · protocol {info.protocol} · series {info.series} · colour{' '}
        {info.color}
      </Typography>
      <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
        {chips.map((c) => (
          <Chip key={c} label={c} />
        ))}
      </Box>
    </Section>
  );
}

const MODE_LABELS: Record<NCMode, string> = {
  ambient: 'Ambient sound',
  nc: 'Noise cancelling',
  ncss: 'NC (sensing)',
  off: 'Off',
};

function NoiseControl({ run, s, type }: { run: Run; s: Session; type: number }) {
  const rx = s.get(1, 0x66, type);
  const state = rx && parseNCASM(rx);
  const ranges = parseNCASMCaps(s.get(1, 0x60, type));
  const [level, setLevel] = useState<number | null>(null);
  if (!state) {
    return <Section title="Noise control">{rx ? 'Unrecognised reply.' : 'Loading…'}</Section>;
  }
  const f = state.fields;
  const send = (mode: NCMode, changes: Record<string, number> = {}) =>
    run(() => s.set(1, buildNCASM(type, mode, { ...f, ...changes })));
  const range = ranges[f.asm_mode ?? 0] ?? { max: 20, min: 0, step: 1 };
  return (
    <Section title="Noise control">
      <ToggleButtonGroup
        exclusive
        onChange={(_, mode: NCMode | null) => mode && send(mode)}
        size="small"
        value={state.mode}
      >
        {ncasmModes(type).map((m) => (
          <ToggleButton key={m} value={m}>
            {MODE_LABELS[m]}
          </ToggleButton>
        ))}
      </ToggleButtonGroup>
      {state.mode === 'nc' && ncValues(type).length > 0 && (
        <Choice
          label="Noise cancelling"
          onChange={(v) => send('nc', { nc_value: v })}
          options={ncValues(type).map((v) => [v, name(NC_VALUES, v)])}
          value={f.nc_value}
        />
      )}
      {state.mode === 'ambient' && 'level' in f && (
        <Box>
          <Typography gutterBottom>Ambient level</Typography>
          <Slider
            marks
            max={range.max}
            min={range.min}
            onChange={(_, v) => setLevel(v)}
            onChangeCommitted={(_, v) => {
              setLevel(null);
              send('ambient', { level: v });
            }}
            step={range.step}
            value={level ?? f.level}
            valueLabelDisplay="auto"
          />
        </Box>
      )}
      {state.mode === 'ambient' && 'asm_mode' in f && (
        <OnOff
          checked={f.asm_mode === 1}
          label="Voice focus"
          onChange={(on) => send('ambient', { asm_mode: Number(on) })}
        />
      )}
      {'noise_adaptive' in f && state.mode === 'nc' && (
        <>
          <OnOff
            checked={f.noise_adaptive === 1}
            label="Adapt to the surroundings"
            onChange={(on) => send('nc', { noise_adaptive: Number(on) })}
          />
          <Choice
            label="Adaptation sensitivity"
            onChange={(v) => send('nc', { na_sensitivity: v })}
            options={[
              [0x00, 'Standard'],
              [0x01, 'High'],
              [0x02, 'Low'],
            ]}
            value={f.na_sensitivity}
          />
        </>
      )}
    </Section>
  );
}

function Equalizer({ run, s, type }: { run: Run; s: Session; type: number }) {
  const caps = parseEQCaps(s.get(1, 0x50, type));
  const param = parseEQParam(s.get(1, 0x56, type));
  const labels = parseEQBands(s.get(1, 0x5a, type));
  const [draft, setDraft] = useState<number[] | null>(null);
  if (!caps || !param) {
    return <Section title="Equaliser">Loading…</Section>;
  }
  const half = (caps.steps - 1) >> 1;
  const levels = draft ?? param.levels;
  const editable = type !== 0x02 && caps.steps > 1;
  return (
    <Section title="Equaliser">
      {caps.presets.length > 0 && (
        <ToggleButtonGroup
          exclusive
          onChange={(_, v: number | null) =>
            v !== null && run(() => s.set(1, buildEQ(type, { ...param, preset: v }, null)))
          }
          size="small"
          sx={{ flexWrap: 'wrap' }}
          value={param.preset}
        >
          {caps.presets.map((p) => (
            <ToggleButton key={p.id} value={p.id}>
              {p.label}
            </ToggleButton>
          ))}
        </ToggleButtonGroup>
      )}
      {param.ult !== undefined && (
        <ToggleButtonGroup
          exclusive
          onChange={(_, v: number | null) =>
            v !== null && run(() => s.set(1, buildEQ(type, { ...param, ult: v }, null)))
          }
          size="small"
          value={param.ult}
        >
          <ToggleButton value={0}>ULT off</ToggleButton>
          <ToggleButton value={1}>ULT 1</ToggleButton>
          <ToggleButton value={2}>ULT 2</ToggleButton>
        </ToggleButtonGroup>
      )}
      {editable &&
        levels
          .map((wire, band) => ({ band, wire }))
          .map(({ band: i, wire }) => (
            <Box key={i}>
              <Typography variant="body2">
                {labels[i] ?? `Band ${i + 1}`}: {wire - half > 0 ? '+' : ''}
                {wire - half}
              </Typography>
              <Slider
                marks
                max={half}
                min={-half}
                onChange={(_, v) => setDraft(levels.with(i, v + half))}
                onChangeCommitted={(_, v) => {
                  const wireLevels = levels.with(i, v + half);
                  setDraft(null);
                  run(() => s.set(1, buildEQ(type, param, wireLevels)));
                }}
                step={1}
                value={wire - half}
              />
            </Box>
          ))}
    </Section>
  );
}

function BassBoost({ run, s }: { run: Run; s: Session }) {
  const caps = s.get(1, 0x50, 0x01);
  const param = s.get(1, 0x56, 0x01);
  const [draft, setDraft] = useState<number | null>(null);
  if (!caps || !param || caps.length < 4 || param.length < 3) {
    return null;
  }
  return (
    <Section title="Bass level">
      <Slider
        marks
        max={s8(byte(caps, 3))}
        min={s8(byte(caps, 2))}
        onChange={(_, v) => setDraft(v)}
        onChangeCommitted={(_, v) => {
          setDraft(null);
          run(() => s.set(1, [0x58, 0x01, v & 0xff]));
        }}
        step={1}
        value={draft ?? s8(byte(param, 2))}
        valueLabelDisplay="auto"
      />
    </Section>
  );
}

const SENSITIVITY: [number, string][] = [
  [0x00, 'Auto'],
  [0x01, 'High'],
  [0x02, 'Low'],
];
const MODE_OUT: [number, string][] = [
  [0x00, 'Short'],
  [0x01, 'Standard'],
  [0x02, 'Long'],
  [0x03, 'Do not end automatically'],
];

function SpeakToChat({ run, s, type }: { run: Run; s: Session; type: number }) {
  const param = s.get(1, 0xf6, type);
  const detail = s.get(1, 0xfa, type);
  if (!param) {
    return <Section title="Speak to chat">Loading…</Section>;
  }
  // TYPE1 detail is sensitivity | voice focus | mode-out; TYPE2 omits voice focus.
  const d = detail ? Array.from(detail.slice(2)) : null;
  const setDetail = (index: number, value: number) =>
    d && run(() => s.set(1, [0xfc, type, ...d.with(index, value)]));
  return (
    <Section title="Speak to chat">
      <OnOff
        checked={param[2] === 0}
        label="Speak to chat"
        onChange={(on) => run(() => s.set(1, [0xf8, type, on ? 0 : 1, param[3] ?? 0]))}
      />
      {d && (
        <>
          <Choice
            label="Voice detection sensitivity"
            onChange={(v) => setDetail(0, v)}
            options={SENSITIVITY}
            value={d[0]}
          />
          <Choice
            label="Mode duration"
            onChange={(v) => setDetail(d.length - 1, v)}
            options={MODE_OUT}
            value={d[d.length - 1]}
          />
          {type === 0x02 && (
            <OnOff
              checked={d[1] === 0}
              label="Voice focus"
              onChange={(on) => setDetail(1, on ? 0 : 1)}
            />
          )}
        </>
      )}
    </Section>
  );
}

function KeyAssign({ run, s }: { run: Run; s: Session }) {
  const keys = parseKeyCaps(s.get(1, 0xf0, 0x03));
  const current = s.get(1, 0xf6, 0x03);
  if (!keys.length || !current) {
    return null;
  }
  const presets = Array.from(current.slice(3, 3 + (current[2] ?? 0)));
  return (
    <Section title="Button functions">
      {keys.map((k, i) => (
        <Choice
          key={k.key}
          label={`${name(KEYS, k.key)} key`}
          onChange={(v) => run(() => s.set(1, [0xf8, 0x03, presets.length, ...presets.with(i, v)]))}
          options={k.presets.map((p) => [p, name(KEY_PRESETS, p)])}
          value={presets[i]}
        />
      ))}
    </Section>
  );
}

function Guidance({ run, s, vg }: { run: Run; s: Session; vg: VoiceGuidance }) {
  const param = vg.type >= 0 ? s.get(2, 0x46, vg.type) : undefined;
  const volumeType = vg.volume;
  const volume = volumeType !== undefined ? s.get(2, 0x46, volumeType) : undefined;
  const [draft, setDraft] = useState<number | null>(null);
  return (
    <Section title="Voice guidance">
      {param && (
        <OnOff
          checked={param[2] === 0}
          label="Voice guidance"
          onChange={(on) => run(() => s.set(2, [0x48, vg.type, on ? 0 : 1]))}
        />
      )}
      {param && vg.language && param.length > 3 && (
        <Typography variant="body2">Language: {name(LANGUAGES, byte(param, 3))}</Typography>
      )}
      {volume && volumeType !== undefined && volume.length > 2 && (
        <Box>
          <Typography gutterBottom>Guidance volume</Typography>
          <Slider
            marks
            max={2}
            min={-2}
            onChange={(_, v) => setDraft(v)}
            onChangeCommitted={(_, v) => {
              setDraft(null);
              run(() => s.set(2, [0x48, volumeType, v & 0xff, 0x00]));
            }}
            step={1}
            value={draft ?? s8(byte(volume, 2))}
            valueLabelDisplay="auto"
          />
        </Box>
      )}
    </Section>
  );
}

function AutoPowerOff({ run, s, type }: { run: Run; s: Session; type: number }) {
  const caps = s.get(1, 0x20, type);
  const param = s.get(1, 0x26, type);
  if (!caps || !param) {
    return null;
  }
  const elements = Array.from(caps.slice(3, 3 + (caps[2] ?? 0)));
  return (
    <Section title="Auto power off">
      <Choice
        label="Turn off after"
        onChange={(v) => run(() => s.set(1, [0x28, type, v, v < 0x10 ? v : (param[3] ?? 0)]))}
        options={elements.map((e) => [e, name(APO, e)])}
        value={param[2]}
      />
    </Section>
  );
}

function Multipoint({ run, s, type }: { run: Run; s: Session; type: number }) {
  const devices = parsePeriList(s.get(2, 0x36, type));
  const act = (action: number, address: string) =>
    run(async () => {
      await s.send(2, [0x3c, type, action, ...new TextEncoder().encode(address)]);
      await s.request(2, [0x36, type]);
    });
  return (
    <Section title="Paired devices">
      <List dense>
        {devices.map((d) => (
          <ListItem
            key={d.address}
            secondaryAction={
              <Button onClick={() => act(d.connected ? 0x00 : 0x01, d.address)} size="small">
                {d.connected ? 'Disconnect' : 'Connect'}
              </Button>
            }
          >
            <ListItemText
              primary={d.name || d.address}
              secondary={`${d.address}${d.connected ? ' · connected' : ''}`}
            />
          </ListItem>
        ))}
      </List>
      <Box>
        <Button onClick={() => run(() => s.send(2, [0x34, type, 0x01, 0x00]))} variant="outlined">
          Enter pairing mode
        </Button>
      </Box>
    </Section>
  );
}

function Setting({ run, s, t }: { run: Run; s: Session; t: Toggle }) {
  const rx = s.get(t.table, t.prefix[0] - 2, t.prefix[1]);
  if (!rx) {
    return null;
  }
  const value = Array.from(rx.slice(2));
  const index = t.options.findIndex((o) => o.value.every((b, i) => value[i] === b));
  const set = (o: number) => {
    const option = t.options[o];
    if (option) {
      run(() => s.set(t.table, [...t.prefix, ...option.value]));
    }
  };
  if (t.options.length === 2 && t.options[0]?.label === 'On') {
    return <OnOff checked={index === 0} label={t.label} onChange={(on) => set(on ? 0 : 1)} />;
  }
  return (
    <Choice
      label={t.label}
      onChange={set}
      options={t.options.map((o, i) => [i, o.label])}
      value={index < 0 ? undefined : index}
    />
  );
}

export default function DevicePanel({
  onClose,
  onError,
  onForget,
  onReconnect,
  session: s,
}: Props) {
  useSyncExternalStore(s.subscribe, s.getVersion);
  const [info, setInfo] = useState<Info | null>(s.info);
  const connected = s.connected;
  // Each connect starts a refresh; the flag is raised during render when `connected` turns on.
  const [refreshing, setRefreshing] = useState(connected);
  const [wasConnected, setWasConnected] = useState(connected);
  if (connected !== wasConnected) {
    setWasConnected(connected);
    if (connected) {
      setRefreshing(true);
    }
  }

  useEffect(() => {
    if (!connected) {
      return;
    }
    const controller = new AbortController();
    const aborted = () => controller.signal.aborted;
    // The cached info and replies render at once; the device is read again in the background.
    void (async () => {
      try {
        let found = s.info;
        if (!found) {
          found = await probe(s);
          s.setInfo(found);
        }
        if (aborted()) {
          return;
        }
        setInfo(found);
        for (const [table, payload] of initialRequests(found)) {
          if (aborted()) {
            return;
          }
          await s.request(table, payload).catch((e: unknown) => console.warn((e as Error).message));
        }
      } catch (e) {
        onError((e as Error).message);
      } finally {
        if (!aborted()) {
          setRefreshing(false);
        }
      }
    })();
    return () => controller.abort();
  }, [connected, s, onError]);

  const run: Run = (action) => {
    action().catch((e: unknown) => onError((e as Error).message));
  };
  const vg = info && voiceGuidance(info);

  const nc = info && ncasmType(info);
  const eq = info && eqType(info);
  const stc = info && stcType(info);
  const apo = info && apoType(info);
  const mp = info && multipointType(info);
  const settings = info ? toggles(info) : [];

  return (
    <Stack spacing={2}>
      <Box sx={{ alignItems: 'center', display: 'flex', gap: 1 }}>
        <Typography sx={{ flexGrow: 1 }}>
          {s.label} ({s.transport.kind})
        </Typography>
        {connected ? (
          <Button onClick={onClose}>Disconnect</Button>
        ) : (
          <Button onClick={onReconnect} variant="contained">
            Reconnect
          </Button>
        )}
        <Button color="error" onClick={onForget} title="Disconnect and revoke this page's access">
          Forget
        </Button>
      </Box>
      {!connected && <Alert severity="warning">The device is disconnected.</Alert>}
      {refreshing && !info && <LinearProgress />}
      {info && (
        // A disabled fieldset disables every native control inside it while the refresh runs.
        <Box
          component="fieldset"
          disabled={refreshing || !connected}
          sx={{
            '&:disabled': { opacity: 0.6 },
            border: 0,
            display: 'flex',
            flexDirection: 'column',
            gap: 2,
            m: 0,
            minWidth: 0,
            p: 0,
            transition: 'opacity 150ms',
          }}
        >
          <Status info={info} s={s} />
          {nc != null && <NoiseControl run={run} s={s} type={nc} />}
          {eq != null && <Equalizer run={run} s={s} type={eq} />}
          {info.t1.has(0x51) && <BassBoost run={run} s={s} />}
          {stc != null && <SpeakToChat run={run} s={s} type={stc} />}
          {info.t1.has(0xf3) && <KeyAssign run={run} s={s} />}
          {vg && <Guidance run={run} s={s} vg={vg} />}
          {mp != null && <Multipoint run={run} s={s} type={mp} />}
          {settings.length > 0 && (
            <Section title="Settings">
              {settings.map((t) => (
                <Setting key={t.id} run={run} s={s} t={t} />
              ))}
            </Section>
          )}
          {apo != null && <AutoPowerOff run={run} s={s} type={apo} />}
          {info.t1.has(0x23) && (
            <Box>
              <Button
                color="error"
                onClick={() =>
                  // The headphones may switch off before acknowledging, so a timeout is not an error.
                  void s
                    .send(1, [0x24, 0x03, 0x01])
                    .catch(() => undefined)
                    .then(onClose)
                }
                variant="outlined"
              >
                Power off
              </Button>
            </Box>
          )}
        </Box>
      )}
    </Stack>
  );
}
