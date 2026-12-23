/** Byte links that carry MDR frames: LE GATT (Web Bluetooth) and classic RFCOMM (Web Serial). */

const BASE = '-6bc7-4802-8e9a-723ceca4bd8f';
export const GATT_SERVICE = `5b833e20${BASE}`;
const TO_ACC = `5b833c60${BASE}`;
const FROM_ACC = `5b833c61${BASE}`;
const WRITABLE_VALUE_LENGTH = `5b833c91${BASE}`;
/** Sony GATT services listed in the protocol documentation, requested only for diagnostics. */
export const SONY_SERVICES = ['05', '09', '0c', '0d', '20', '24', '25', '26', '27', '28'].map(
  (n) => `5b833e${n}${BASE}`,
);
/** RFCOMM service class of the v2 MDR protocol. */
export const RFCOMM_SERVICE = '956c7b26-d49a-4ba8-b03f-b17d393cb6e2';

export interface Transport {
  readonly id: string;
  /** Identifies the device across page loads, for routes and bookmarks. */
  readonly key: string;
  readonly kind: 'GATT' | 'RFCOMM';
  label: string;
  close(): Promise<void>;
  /** Revoke the page's permission to use the device. */
  forget(): Promise<void>;
  /** Open the link. `onData` receives each chunk; `onClose` fires when the link drops. */
  open(onData: (data: Uint8Array) => void, onClose: () => void): Promise<void>;
  write(data: Uint8Array): Promise<void>;
}

export class GATTTransport implements Transport {
  readonly kind = 'GATT';
  label: string;
  private toAcc: BluetoothRemoteGATTCharacteristic | null = null;
  private writeLength = 17;
  readonly device: BluetoothDevice;

  constructor(device: BluetoothDevice) {
    this.device = device;
    this.label = device.name ?? device.id;
  }

  get id(): string {
    return `gatt:${this.device.id}`;
  }

  get key(): string {
    return `le-${this.device.id}`;
  }

  close(): Promise<void> {
    this.device.gatt?.disconnect();
    return Promise.resolve();
  }

  async forget(): Promise<void> {
    await this.device.forget();
  }

  async open(onData: (data: Uint8Array) => void, onClose: () => void): Promise<void> {
    if (!this.device.gatt) {
      throw new Error('The device has no GATT server.');
    }
    this.device.addEventListener('gattserverdisconnected', onClose, { once: true });
    const server = await this.device.gatt.connect();
    let service: BluetoothRemoteGATTService;
    try {
      service = await server.getPrimaryService(GATT_SERVICE);
    } catch (e) {
      const found = await server.getPrimaryServices().catch(() => []);
      server.disconnect();
      const sony = found.map((s) => s.uuid.slice(0, 8)).join(', ') || 'none';
      throw new Error(
        `${this.label} does not expose the MDR over GATT service (${(e as Error).message}). ` +
          `Sony services found: ${sony}. Connect it as a classic device instead.`,
        { cause: e },
      );
    }
    this.toAcc = await service.getCharacteristic(TO_ACC);
    try {
      const value = await (await service.getCharacteristic(WRITABLE_VALUE_LENGTH)).readValue();
      this.writeLength = value.getUint16(0);
    } catch {
      // The characteristic is optional and the default length applies without it.
    }
    const fromAcc = await service.getCharacteristic(FROM_ACC);
    fromAcc.addEventListener('characteristicvaluechanged', () => {
      const v = fromAcc.value;
      if (v) {
        onData(new Uint8Array(v.buffer, v.byteOffset, v.byteLength).slice());
      }
    });
    await fromAcc.startNotifications();
  }

  async write(data: Uint8Array): Promise<void> {
    for (let i = 0; i < data.length; i += this.writeLength) {
      await this.toAcc?.writeValueWithoutResponse(data.slice(i, i + this.writeLength));
    }
  }
}

// Web Serial is not in the TypeScript DOM library; only the members used here are declared.
export interface SerialPortLike {
  readable: ReadableStream<Uint8Array> | null;
  writable: WritableStream<Uint8Array> | null;
  close(): Promise<void>;
  forget(): Promise<void>;
  getInfo(): { bluetoothServiceClassId?: number | string };
  open(options: { baudRate: number }): Promise<void>;
}

export interface SerialLike {
  getPorts(): Promise<SerialPortLike[]>;
  requestPort(options: {
    allowedBluetoothServiceClassIds: string[];
    filters: { bluetoothServiceClassId: string }[];
  }): Promise<SerialPortLike>;
}

export function serial(): SerialLike | undefined {
  return (navigator as Navigator & { serial?: SerialLike }).serial;
}

let serialCount = 0;
/**
 * Pending close of each port. Opening a port before its close finishes fails, and several
 * transports can wrap the same port (one per startup scan).
 */
const closing = new WeakMap<SerialPortLike, Promise<void>>();

export class SerialTransport implements Transport {
  readonly id: string;
  readonly kind = 'RFCOMM';
  label = 'Classic device';
  readonly port: SerialPortLike;
  private reader: ReadableStreamDefaultReader<Uint8Array> | null = null;

  constructor(port: SerialPortLike) {
    this.port = port;
    this.id = `rfcomm:${++serialCount}`;
  }

  /** Headphones BD address from the BLE_SETUP capability, when the device reports one. */
  address: string | null = null;
  /** Position among known ports with the same model name, used when no address is known. */
  ordinal = 1;

  // The browser exposes no stable port ID, so the key falls back to the model name and ordinal.
  get key(): string {
    if (this.address) {
      return `classic-${this.address}`;
    }
    return `classic-${this.label}${this.ordinal > 1 ? `-${this.ordinal}` : ''}`;
  }

  close(): Promise<void> {
    const done = (async () => {
      await this.reader?.cancel().catch(() => undefined);
      await this.port.close().catch(() => undefined);
    })();
    closing.set(this.port, done);
    return done;
  }

  async forget(): Promise<void> {
    await this.port.forget();
  }

  async open(onData: (data: Uint8Array) => void, onClose: () => void): Promise<void> {
    await closing.get(this.port);
    try {
      // The baud rate is required by the API and has no effect on RFCOMM.
      await this.port.open({ baudRate: 115200 });
    } catch (e) {
      // InvalidStateError: this page already holds the port (a hot reload, for example).
      // NetworkError: the channel could not be opened, and Chrome does not report why.
      const reason =
        e instanceof DOMException && e.name === 'InvalidStateError'
          ? 'This page already has the connection open. Reload the page and try again.'
          : 'Could not open the connection. Check that the headphones are on, in range, and ' +
            'connected in the system Bluetooth settings, and that no other program (another ' +
            'Sound Affix window, the mdrtool CLI, or a phone app) is using them. If this keeps ' +
            'happening, restart the browser (chrome://restart).';
      throw new Error(`${reason} (${e instanceof Error ? e.message : String(e)})`, { cause: e });
    }
    if (!this.port.readable) {
      throw new Error('The port is not readable.');
    }
    const reader = this.port.readable.getReader();
    this.reader = reader;
    void (async () => {
      try {
        for (;;) {
          const { done, value } = await reader.read();
          if (done) {
            break;
          }
          onData(value);
        }
      } catch (e) {
        console.warn('RFCOMM read failed:', (e as Error).message);
      } finally {
        reader.releaseLock();
        onClose();
      }
    })();
  }

  async write(data: Uint8Array): Promise<void> {
    if (!this.port.writable) {
      throw new Error('The port is closed.');
    }
    const writer = this.port.writable.getWriter();
    try {
      await writer.write(data);
    } finally {
      writer.releaseLock();
    }
  }
}
