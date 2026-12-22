import { useCallback, useEffect, useState } from 'react';
import {
  Alert,
  AppBar,
  Box,
  Button,
  Checkbox,
  Container,
  FormControlLabel,
  IconButton,
  LinearProgress,
  Link,
  Snackbar,
  Stack,
  ToggleButton,
  ToggleButtonGroup,
  Toolbar,
  Typography,
} from '@mui/material';
import DevicePanel from './DevicePanel.tsx';
import { deviceAddress, modelName } from './features.ts';
import { Session } from './session.ts';
import {
  GATT_SERVICE,
  GATTTransport,
  RFCOMM_SERVICE,
  SONY_SERVICES,
  SerialTransport,
  serial,
  type SerialPortLike,
  type Transport,
} from './transport.ts';

const SONY_COMPANY_ID = 0x012d;
// SONY_AUDIO v2 advertisement: `04 00 02 | chunk count | B0 | 11-byte BASIC_INFORMATION`, where
// cap1 bit 3 (byte 14) marks MDR over GATT as reachable. v1 advertisements never set it.
// ponytail: assumes BASIC_INFORMATION is the first chunk; "show all" covers other orders.
const GATT_ADVERTISEMENT = {
  companyIdentifier: SONY_COMPANY_ID,
  dataPrefix: Uint8Array.of(4, 0, 2, 0, 0xb0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0x08),
  mask: Uint8Array.of(0xff, 0xff, 0xff, 0, 0xff, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0x08),
};

function isMDRPort(port: SerialPortLike): boolean {
  const id = port.getInfo().bluetoothServiceClassId;
  return typeof id === 'string' && id.toLowerCase() === RFCOMM_SERVICE;
}

const ROUTE = /^#\/device\/(.+)$/;

// Chromium on Linux keeps Web Bluetooth behind flags; desktop Linux only, not Android or ChromeOS.
function isChromiumOnLinux(): boolean {
  const data = (
    navigator as Navigator & {
      userAgentData?: { brands: { brand: string }[]; platform: string };
    }
  ).userAgentData;
  if (data) {
    return data.platform === 'Linux' && data.brands.some((b) => b.brand === 'Chromium');
  }
  const ua = navigator.userAgent;
  return ua.includes('Linux') && !/Android|CrOS/.test(ua) && ua.includes('Chrome/');
}

function readRoute(): string {
  const m = ROUTE.exec(location.hash);
  return m?.[1] ? decodeURIComponent(m[1]) : '';
}

// Hash routes work on a static host and survive a refresh or a bookmark.
function navigate(key: string): void {
  location.hash = key ? `#/device/${encodeURIComponent(key)}` : '#/';
}

// Serial ports have no device name or stable ID. The model name labels them, and the BD address
// (or, without one, the model name and its position among same-model ports) forms their route.
async function labelPort(session: Session, peers: readonly Transport[]): Promise<void> {
  const t = session.transport;
  if (!(t instanceof SerialTransport)) {
    return;
  }
  session.label = await modelName(session);
  t.address = await deviceAddress(session).catch(() => null);
  if (!t.address) {
    const same = peers.filter(
      (p) => p !== t && p instanceof SerialTransport && !p.address && p.label === t.label,
    );
    t.ordinal = 1 + same.length;
  }
}

export default function App() {
  const [sessions, setSessions] = useState<Session[]>([]);
  const [selected, setSelected] = useState(readRoute);
  const [known, setKnown] = useState<Transport[]>([]);
  const [allDevices, setAllDevices] = useState(false);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  // Without the Web Locks API there is no way to coordinate windows, so this window owns devices.
  const [owner, setOwner] = useState(!('locks' in navigator));
  const gatt = 'bluetooth' in navigator;
  const rfcomm = serial() !== undefined;
  const supported = gatt || rfcomm;

  useEffect(() => {
    const onHash = () => setSelected(readRoute());
    window.addEventListener('hashchange', onHash);
    return () => window.removeEventListener('hashchange', onHash);
  }, []);

  useEffect(() => {
    // One window connects devices at a time. Competing opens of one RFCOMM service can leave
    // Chrome on Linux with a stale BlueZ profile that only a browser restart clears. Other
    // windows queue for the lock and take over when the owner closes.
    if (!('locks' in navigator)) {
      return;
    }
    const controller = new AbortController();
    let release: () => void = () => undefined;
    const held = new Promise<void>((resolve) => {
      release = resolve;
    });
    navigator.locks
      .request('mdrtool', { signal: controller.signal }, () => {
        setOwner(true);
        return held;
      })
      .catch(() => undefined);
    return () => {
      controller.abort();
      release();
    };
  }, []);

  useEffect(() => {
    if (!owner) {
      return;
    }
    // Previously permitted devices and ports; only some browsers implement `getDevices`.
    const controller = new AbortController();
    const aborted = () => controller.signal.aborted;
    const opened: Session[] = [];
    void (async () => {
      const bluetooth: Partial<Bluetooth> | undefined = (navigator as Partial<Navigator>).bluetooth;
      const devices = await bluetooth?.getDevices?.().catch(() => []);
      const ports = await serial()
        ?.getPorts()
        .catch(() => []);
      if (aborted()) {
        return;
      }
      const all: Transport[] = [
        ...(ports ?? []).filter(isMDRPort).map((p) => new SerialTransport(p)),
        ...(devices ?? []).map((d) => new GATTTransport(d)),
      ];
      setKnown(all);
      // Connect every known device that is reachable; the rest stay in the known list.
      setBusy(all.length > 0);
      for (const t of all) {
        if (aborted()) {
          break;
        }
        const session = new Session(t);
        try {
          await session.connect();
          opened.push(session);
          await labelPort(session, all);
          if (aborted()) {
            break;
          }
          setSessions((prev) => [...prev, session]);
          // A bookmarked or refreshed route wins; otherwise the first device opens.
          if (!readRoute()) {
            navigate(t.key);
          }
        } catch (e) {
          console.warn('Could not connect to %s: %s', t.label, (e as Error).message);
          await t.close();
        }
      }
      setBusy(false);
    })();
    return () => {
      controller.abort();
      for (const session of opened) {
        session.disconnect();
      }
    };
  }, [owner]);

  const open = useCallback(
    async (transport: Transport) => {
      setBusy(true);
      try {
        const session = sessions.find((s) => s.id === transport.id) ?? new Session(transport);
        if (!session.connected) {
          await session.connect();
          await labelPort(session, known);
        }
        setSessions((prev) => (prev.includes(session) ? prev : [...prev, session]));
        navigate(transport.key);
      } catch (e) {
        setError((e as Error).message);
      } finally {
        setBusy(false);
      }
    },
    [known, sessions],
  );

  const remember = (t: Transport) =>
    setKnown((prev) => (prev.some((k) => k.id === t.id) ? prev : [...prev, t]));

  const addClassic = async () => {
    try {
      const api = serial();
      if (!api) {
        throw new Error('This browser does not provide Web Serial.');
      }
      const port = await api.requestPort({
        allowedBluetoothServiceClassIds: [RFCOMM_SERVICE],
        filters: [{ bluetoothServiceClassId: RFCOMM_SERVICE }],
      });
      const transport =
        known.find((k) => k instanceof SerialTransport && k.port === port) ??
        new SerialTransport(port);
      remember(transport);
      await open(transport);
    } catch (e) {
      if ((e as DOMException).name !== 'NotFoundError') {
        setError((e as Error).message);
      }
    }
  };

  const addLE = async () => {
    try {
      const optionalServices = [GATT_SERVICE, ...SONY_SERVICES];
      // Exclusion matches by name (there is no ID filter) and is not allowed with acceptAllDevices.
      const exclusionFilters = known
        .filter((k): k is GATTTransport => k instanceof GATTTransport)
        .flatMap((k) => (k.device.name ? [{ name: k.device.name }] : []));
      // `exclusionFilters` (Chrome 114) is missing from the Web Bluetooth type definitions.
      const options: RequestDeviceOptions & { exclusionFilters?: BluetoothLEScanFilter[] } =
        allDevices
          ? { acceptAllDevices: true, optionalServices }
          : {
              filters: [{ services: [GATT_SERVICE] }, { manufacturerData: [GATT_ADVERTISEMENT] }],
              optionalServices,
              ...(exclusionFilters.length > 0 && { exclusionFilters }),
            };
      const device = await navigator.bluetooth.requestDevice(options);
      const transport =
        known.find((k) => k instanceof GATTTransport && k.device.id === device.id) ??
        new GATTTransport(device);
      remember(transport);
      await open(transport);
    } catch (e) {
      if ((e as DOMException).name !== 'NotFoundError') {
        setError((e as Error).message);
      }
    }
  };

  const close = (session: Session) => {
    session.disconnect();
    const rest = sessions.filter((s) => s !== session);
    setSessions(rest);
    navigate(rest[0]?.transport.key ?? '');
  };

  // Revoking the permission stops the startup connect; the system pairing is not changed.
  const forget = (session: Session) => {
    close(session);
    void session.transport.forget().then(
      () => setKnown((prev) => prev.filter((k) => k.id !== session.id)),
      (e: unknown) => setError((e as Error).message),
    );
  };

  const current = sessions.find((s) => s.transport.key === selected);
  const idle = known.filter((k) => !sessions.some((s) => s.id === k.id));

  return (
    <>
      <AppBar position="sticky">
        <Toolbar sx={{ flexWrap: 'wrap', gap: 1 }}>
          <Typography component="h1" sx={{ flexGrow: 1 }} variant="h6">
            <Link color="inherit" href="#/" underline="none">
              Sound Affix
            </Link>
          </Typography>
          {sessions.length > 0 && (
            <ToggleButtonGroup
              exclusive
              onChange={(_, key: string | null) => key !== null && navigate(key)}
              size="small"
              sx={{ bgcolor: 'background.paper', flexWrap: 'wrap' }}
              value={selected}
            >
              {sessions.map((s) => (
                <ToggleButton key={s.id} value={s.transport.key}>
                  {s.label}
                </ToggleButton>
              ))}
            </ToggleButtonGroup>
          )}
          <Button
            color="inherit"
            disabled={!rfcomm || busy || !owner}
            onClick={() => void addClassic()}
            variant="outlined"
          >
            Add classic device
          </Button>
          <Button
            color="inherit"
            disabled={!gatt || busy || !owner}
            onClick={() => void addLE()}
            variant="outlined"
          >
            Add LE device
          </Button>
        </Toolbar>
      </AppBar>
      <Container maxWidth={false} sx={{ maxWidth: 1030, py: 3 }}>
        {supported && !owner && (
          <Alert severity="info" sx={{ mb: 2 }}>
            Sound Affix is open in another window. This window takes over when that one closes.
          </Alert>
        )}
        {!supported && (
          <Alert severity="error">
            This browser provides neither Web Serial nor Web Bluetooth. Use a Chromium-based browser
            (version 117 or later) over HTTPS or localhost.
          </Alert>
        )}
        {supported && !current && selected && busy && <LinearProgress />}
        {supported && !current && !(selected && busy) && (
          <Stack spacing={2}>
            {selected && (
              <Alert severity="info">
                The device in this link is not connected. Connect it from the list below.
              </Alert>
            )}
            {isChromiumOnLinux() && (
              <Alert severity="info">
                On Linux, Bluetooth LE support may need a flag. Open{' '}
                <code>chrome://flags/#enable-web-bluetooth</code> in the address bar, set it to{' '}
                <b>Enabled</b>, and restart the browser.
              </Alert>
            )}
            <Typography>
              Pair and connect the headphones in your system Bluetooth settings first. Most
              headphones connect as classic devices: choose <b>Add classic device</b> and pick the
              headphones from the list. Headphones paired as LE Audio connect with{' '}
              <b>Add LE device</b>. Both methods work like the{' '}
              <Link href="https://github.com/Tatsh/mdrtool">mdrtool command-line tool</Link>.
            </Typography>
            {gatt && (
              <FormControlLabel
                control={
                  <Checkbox
                    checked={allDevices}
                    onChange={(e) => setAllDevices(e.target.checked)}
                  />
                }
                label="Show all Bluetooth LE devices in the picker"
              />
            )}
            {idle.length > 0 && <Typography variant="h6">Known devices</Typography>}
            {idle.map((t) => (
              <Box key={t.id} sx={{ alignItems: 'center', display: 'flex', gap: 1 }}>
                <Button disabled={busy || !owner} onClick={() => void open(t)} variant="contained">
                  Connect {t.label} ({t.kind})
                </Button>
                <IconButton
                  aria-label={`Forget ${t.label}`}
                  onClick={() =>
                    void t.forget().then(
                      () => setKnown((prev) => prev.filter((k) => k !== t)),
                      (e: unknown) => setError((e as Error).message),
                    )
                  }
                  size="small"
                  title="Forget this device"
                >
                  ×
                </IconButton>
              </Box>
            ))}
          </Stack>
        )}
        {current && (
          <DevicePanel
            key={current.id}
            onClose={() => close(current)}
            onError={setError}
            onForget={() => forget(current)}
            onReconnect={() => void open(current.transport)}
            session={current}
          />
        )}
      </Container>
      <Snackbar autoHideDuration={6000} onClose={() => setError('')} open={error !== ''}>
        <Alert onClose={() => setError('')} severity="error" variant="filled">
          {error}
        </Alert>
      </Snackbar>
    </>
  );
}
