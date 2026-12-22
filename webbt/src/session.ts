/** The MDR stop-and-wait link over any transport, and a store of the latest replies. */
import { ACK, DATA_TYPE, FrameBuffer, byte, encode, hex, tableOf } from './protocol.ts';
import type { Info } from './features.ts';
import type { Transport } from './transport.ts';

/** Key of a stored reply: table, RET opcode, and inquired type. */
export function key(table: number, getOpcode: number, type: number): string {
  return `${table}:${getOpcode + 1}:${type}`;
}

// NTFY opcodes sit two above their RET (x5 -> x3, x9 -> x7, xD -> xB); fold them onto the RET.
function retOpcode(op: number): number {
  return [0x5, 0x9, 0xd].includes(op & 0xf) ? op - 2 : op;
}

type Waiter = (table: number, payload: Uint8Array) => boolean;

export class Session {
  /** Device info from the connect handshake, kept while the session exists. */
  info: Info | null = null;
  readonly transport: Transport;
  connected = false;
  private ackWaiter: (() => void) | null = null;
  private commands: Promise<unknown> = Promise.resolve();
  private frames = new FrameBuffer();
  private lastRxSeq: number | null = null;
  private listeners = new Set<() => void>();
  private store = new Map<string, Uint8Array>();
  private txSeq = 0;
  private version = 0;
  private waiters = new Set<Waiter>();
  private writes: Promise<unknown> = Promise.resolve();

  constructor(transport: Transport) {
    this.transport = transport;
  }

  get id(): string {
    return this.transport.id;
  }

  get label(): string {
    return this.transport.label;
  }

  set label(value: string) {
    this.transport.label = value;
    this.changed();
  }

  async connect(): Promise<void> {
    this.frames = new FrameBuffer();
    this.lastRxSeq = null;
    this.txSeq = 0;
    await this.transport.open(
      (data) => this.receive(data),
      () => {
        this.connected = false;
        this.changed();
      },
    );
    this.connected = true;
    this.changed();
  }

  disconnect(): void {
    this.connected = false;
    this.changed();
    void this.transport.close();
  }

  /** Store the device info. RFCOMM ports have no device name, so the model labels the session. */
  setInfo(info: Info): void {
    this.info = info;
    if (this.transport.kind === 'RFCOMM' && info.model) {
      this.label = info.model;
    }
  }

  get(table: number, getOpcode: number, type: number): Uint8Array | undefined {
    return this.store.get(key(table, getOpcode, type));
  }

  getVersion = (): number => this.version;

  subscribe = (listener: () => void): (() => void) => {
    this.listeners.add(listener);
    return () => this.listeners.delete(listener);
  };

  /** Send a GET (`opcode | type`) and resolve with the matching RET payload. */
  request(table: number, payload: Iterable<number>, timeout = 2000): Promise<Uint8Array> {
    const bytes = Uint8Array.from(payload);
    return new Promise((resolve, reject) => {
      const retOp = byte(bytes, 0) + 1;
      const waiter: Waiter = (t, rx) => {
        if (t !== table || rx[0] !== retOp || rx[1] !== bytes[1]) {
          return false;
        }
        clearTimeout(timer);
        resolve(rx);
        return true;
      };
      const timer = setTimeout(() => {
        this.waiters.delete(waiter);
        reject(new Error(`No reply to ${hex(bytes)}.`));
      }, timeout);
      this.waiters.add(waiter);
      this.send(table, bytes).catch((e: unknown) => {
        clearTimeout(timer);
        this.waiters.delete(waiter);
        reject(e instanceof Error ? e : new Error(String(e)));
      });
    });
  }

  /** Send a payload and wait for its acknowledgement. Commands are sent one at a time. */
  send(table: number, payload: Iterable<number>): Promise<void> {
    const bytes = Uint8Array.from(payload);
    const run = this.commands.then(async () => {
      if (!this.connected) {
        throw new Error('The device is disconnected.');
      }
      const dataType = DATA_TYPE[table];
      if (dataType === undefined) {
        throw new Error(`Command table ${table} is unknown.`);
      }
      for (let attempt = 0; attempt < 3; attempt++) {
        const acknowledged = new Promise<boolean>((resolve) => {
          const timer = setTimeout(() => resolve(false), 1000);
          this.ackWaiter = () => {
            clearTimeout(timer);
            resolve(true);
          };
        });
        await this.write(encode(dataType, this.txSeq, bytes));
        if (await acknowledged) {
          return;
        }
      }
      throw new Error('No acknowledgement from the headphones.');
    });
    this.commands = run.catch(() => undefined);
    return run;
  }

  /** Send a SET, then GET the same type again (SET opcode minus 2) to refresh the store. */
  async set(table: number, payload: Iterable<number>): Promise<void> {
    const bytes = Uint8Array.from(payload);
    await this.send(table, bytes);
    await this.request(table, [byte(bytes, 0) - 2, byte(bytes, 1)]).catch(() => undefined);
  }

  private changed(): void {
    this.version++;
    for (const listener of this.listeners) {
      listener();
    }
  }

  private receive(data: Uint8Array): void {
    console.debug('RX %s', hex(data));
    for (const { dataType, payload, seq } of this.frames.feed(data)) {
      if (dataType === ACK) {
        console.debug('RX ack seq %d', seq);
        this.txSeq = seq;
        this.ackWaiter?.();
        this.ackWaiter = null;
        continue;
      }
      const table = tableOf(dataType);
      console.debug('RX data table %d: %s', table, hex(payload));
      void this.write(encode(ACK, 1 - seq, new Uint8Array()));
      if (seq === this.lastRxSeq) {
        continue;
      }
      this.lastRxSeq = seq;
      if (payload.length >= 2) {
        this.store.set(`${table}:${retOpcode(byte(payload, 0))}:${payload[1]}`, payload);
      }
      for (const waiter of this.waiters) {
        if (waiter(table, payload)) {
          this.waiters.delete(waiter);
        }
      }
      this.changed();
    }
  }

  private write(frame: Uint8Array): Promise<void> {
    const run = this.writes.then(async () => {
      console.debug('TX %s', hex(frame));
      await this.transport.write(frame);
    });
    this.writes = run.catch(() => undefined);
    return run;
  }
}
