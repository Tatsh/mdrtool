/** Frame codec and reassembly for the MDR ("Tandem") protocol, ported from `mdrtool.protocol`. */

export const START = 0x3e;
export const END = 0x3c;
export const ESC = 0x3d;
export const ACK = 0x01;
/** Command table number to the data type byte (`DATA_MDR` / `DATA_MDR_NO2`). */
export const DATA_TYPE: Record<number, number> = { 1: 0x0c, 2: 0x0e };
const TABLE_OF: Record<number, number> = { 0x0c: 1, 0x0e: 2 };

export interface Frame {
  dataType: number;
  payload: Uint8Array;
  seq: number;
}

export function encode(dataType: number, seq: number, payload: Uint8Array): Uint8Array {
  const n = payload.length;
  const body = [dataType, seq, (n >>> 24) & 0xff, (n >>> 16) & 0xff, (n >>> 8) & 0xff, n & 0xff];
  body.push(...payload);
  body.push(body.reduce((a, b) => a + b, 0) & 0xff);
  const out = [START];
  for (const b of body) {
    if (b === START || b === END || b === ESC) {
      out.push(ESC, b & ~0x10);
    } else {
      out.push(b);
    }
  }
  out.push(END);
  return Uint8Array.from(out);
}

export function decode(frame: Uint8Array): Frame {
  if (frame.length < 9 || frame[0] !== START || frame[frame.length - 1] !== END) {
    throw new Error('Frame markers are missing.');
  }
  const body: number[] = [];
  for (let i = 1; i < frame.length - 1; i++) {
    body.push(frame[i] === ESC ? frame[++i] | 0x10 : frame[i]);
  }
  const sum = body.slice(0, -1).reduce((a, b) => a + b, 0) & 0xff;
  if (sum !== body[body.length - 1]) {
    throw new Error('Frame checksum is wrong.');
  }
  const len = ((body[2] << 24) | (body[3] << 16) | (body[4] << 8) | body[5]) >>> 0;
  if (len !== body.length - 7) {
    throw new Error('Frame length field disagrees with the payload length.');
  }
  return { dataType: body[0], payload: Uint8Array.from(body.slice(6, -1)), seq: body[1] };
}

export function tableOf(dataType: number): number {
  return TABLE_OF[dataType] ?? dataType;
}

/** Reassembles frames from a byte stream, buffering a partial frame between calls. */
export class FrameBuffer {
  private buf: number[] = [];

  feed(data: Uint8Array): Frame[] {
    this.buf.push(...data);
    const frames: Frame[] = [];
    for (;;) {
      const start = this.buf.indexOf(START);
      const end = start < 0 ? -1 : this.buf.indexOf(END, start);
      if (end < 0) {
        return frames;
      }
      const raw = Uint8Array.from(this.buf.slice(start, end + 1));
      this.buf.splice(0, end + 1);
      try {
        frames.push(decode(raw));
      } catch (e) {
        console.warn('Dropped a frame (%s): %s', (e as Error).message, hex(raw));
      }
    }
  }
}

export function hex(data: Iterable<number>): string {
  return Array.from(data, (b) => b.toString(16).padStart(2, '0')).join(' ');
}
