import { strict as assert } from 'node:assert';
import { test } from 'vitest';
import { buildNCASM, parseEQParam, parseNCASM } from './features.ts';
import { FrameBuffer, decode, encode, hex } from './protocol.ts';
import { SerialTransport, type SerialPortLike } from './transport.ts';

test('encode matches the frame the Python codec produces', () => {
  assert.equal(hex(encode(0x0c, 0, Uint8Array.of(0x00, 0x00))), '3e 0c 00 00 00 00 02 00 00 0e 3c');
});

test('escaped bytes round-trip', () => {
  const payload = Uint8Array.of(0x3c, 0x3d, 0x3e, 0x01);
  const frame = encode(0x0e, 1, payload);
  assert.deepEqual(decode(frame), { dataType: 0x0e, payload, seq: 1 });
});

test('FrameBuffer reassembles split frames', () => {
  const frame = encode(0x0c, 1, Uint8Array.of(0x01, 0x00, 0x03));
  const buf = new FrameBuffer();
  assert.deepEqual(buf.feed(frame.slice(0, 5)), []);
  assert.equal(buf.feed(frame.slice(5)).length, 1);
});

test('NC/ASM type 17 parses and rebuilds', () => {
  const state = parseNCASM(Uint8Array.of(0x67, 0x17, 0x01, 0x01, 0x01, 0x00, 0x0a));
  assert.equal(state?.mode, 'ambient');
  assert.deepEqual(
    buildNCASM(0x17, 'nc', state.fields),
    [0x68, 0x17, 0x01, 0x01, 0x00, 0x00, 0x0a],
  );
});

test('classic route keys prefer the address, then number same-model ports', () => {
  const port: SerialPortLike = {
    close: () => Promise.resolve(),
    forget: () => Promise.resolve(),
    getInfo: () => ({}),
    open: () => Promise.resolve(),
    readable: null,
    writable: null,
  };
  const first = new SerialTransport(port);
  const second = new SerialTransport(port);
  first.label = second.label = 'WH-1000XM5';
  second.ordinal = 2;
  assert.equal(first.key, 'classic-WH-1000XM5');
  assert.equal(second.key, 'classic-WH-1000XM5-2');
  second.address = 'AC:80:0A:1B:5A:09';
  assert.equal(second.key, 'classic-AC:80:0A:1B:5A:09');
});

test('EQ parameter with the ULT layout under type 00', () => {
  assert.deepEqual(parseEQParam(Uint8Array.of(0x57, 0x00, 0x10, 0x01, 0x02, 0x05, 0x06)), {
    levels: [5, 6],
    preset: 0x10,
    ult: 0x01,
  });
});
