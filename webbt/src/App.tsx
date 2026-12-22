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
  Link,
  Snackbar,
  Stack,
  ToggleButton,
  ToggleButtonGroup,
  Toolbar,
  Typography,
} from '@mui/material';
import DevicePanel from './DevicePanel.tsx';
import { modelName } from './features.ts';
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

export default function App() {
  const [sessions, setSessions] = useState<Session[]>([]);
  const [selected, setSelected] = useState('');
  const [known, setKnown] = useState<Transport[]>([]);
  const [allDevices, setAllDevices] = useState(false);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const gatt = 'bluetooth' in navigator;
  const rfcomm = serial() !== undefined;
  const supported = gatt || rfcomm;

  useEffect(() => {
    // Previously permitted devices and ports; only some browsers implement `getDevices`.
    let cancelled = false;
    void (async () => {
      const devices = await navigator.bluetooth?.getDevices?.().catch(() => []);
      const ports = await serial()
        ?.getPorts()
        .catch(() => []);
      if (cancelled) return;
      const classic = (ports ?? []).filter(isMDRPort).map((p) => new SerialTransport(p));
      setKnown([...(devices ?? []).map((d) => new GATTTransport(d)), ...classic]);
      // Serial ports have no device name, so read the model name over a short connection.
      setBusy(classic.length > 0);
      for (const t of classic) {
        const session = new Session(t);
        try {
          await session.connect();
          t.label = await modelName(session);
          setKnown((prev) => [...prev]);
        } catch (e) {
          console.warn('Could not read the model name:', (e as Error).message);
        } finally {
          await t.close();
        }
      }
      setBusy(false);
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  const open = useCallback(
    async (transport: Transport) => {
      setBusy(true);
      try {
        const session = sessions.find((s) => s.id === transport.id) ?? new Session(transport);
        if (!session.connected) {
          await session.connect();
        }
        setSessions((prev) => (prev.includes(session) ? prev : [...prev, session]));
        setSelected(transport.id);
      } catch (e) {
        setError((e as Error).message);
      } finally {
        setBusy(false);
      }
    },
    [sessions],
  );

  const remember = (t: Transport) =>
    setKnown((prev) => (prev.some((k) => k.id === t.id) ? prev : [...prev, t]));

  const addClassic = async () => {
    try {
      const port = await serial()!.requestPort({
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
      const device = await navigator.bluetooth.requestDevice(
        allDevices
          ? { acceptAllDevices: true, optionalServices }
          : {
              filters: [{ services: [GATT_SERVICE] }, { manufacturerData: [GATT_ADVERTISEMENT] }],
              optionalServices,
            },
      );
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
    setSelected(rest[0]?.id ?? '');
  };

  const current = sessions.find((s) => s.id === selected);
  const idle = known.filter((k) => !sessions.some((s) => s.id === k.id));

  return (
    <>
      <AppBar position="sticky">
        <Toolbar sx={{ flexWrap: 'wrap', gap: 1 }}>
          <Typography component="h1" sx={{ flexGrow: 1 }} variant="h6">
            mdrtool
          </Typography>
          {sessions.length > 1 && (
            <ToggleButtonGroup
              exclusive
              onChange={(_, id: string | null) => id !== null && setSelected(id)}
              size="small"
              sx={{ bgcolor: 'background.paper', flexWrap: 'wrap' }}
              value={selected}
            >
              {sessions.map((s) => (
                <ToggleButton key={s.id} value={s.id}>
                  {s.label}
                </ToggleButton>
              ))}
            </ToggleButtonGroup>
          )}
          <Button
            color="inherit"
            disabled={!rfcomm || busy}
            onClick={addClassic}
            variant="outlined"
          >
            Add classic device
          </Button>
          <Button color="inherit" disabled={!gatt || busy} onClick={addLE} variant="outlined">
            Add LE device
          </Button>
        </Toolbar>
      </AppBar>
      <Container maxWidth="md" sx={{ py: 3 }}>
        {!supported && (
          <Alert severity="error">
            This browser provides neither Web Serial nor Web Bluetooth. Use a Chromium-based browser
            (version 117 or later) over HTTPS or localhost.
          </Alert>
        )}
        {supported && !current && (
          <Stack spacing={2}>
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
                <Button disabled={busy} onClick={() => void open(t)} variant="contained">
                  Connect {t.label} ({t.kind})
                </Button>
                <IconButton
                  aria-label={`Forget ${t.label}`}
                  onClick={() =>
                    void t.forget().then(
                      () => setKnown((prev) => prev.filter((k) => k !== t)),
                      (e: Error) => setError(e.message),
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
