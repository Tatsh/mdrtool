from __future__ import annotations

from typing import TYPE_CHECKING, Self
import asyncio
import importlib
import socket

from bleak.exc import BleakError
import pytest

from mdrtool.constants import SERVICE_UUIDS
from mdrtool.transport import (
    BleakTransport,
    IOBluetoothTransport,
    RFCOMMTransport,
    Transport,
    UnknownBackendError,
    UnsupportedPlatform,
    WinRTTransport,
    default_backend,
    get_backend,
)

if TYPE_CHECKING:
    from unittest.mock import Mock

    from pytest_mock import MockerFixture

_SDP_RESPONSE = bytes(
    (0x07, 0x00, 0x00, 0x00, 0x18, 0x00, 0x15, 0x35, 0x13, 0x35, 0x11, 0x09, 0x00, 0x04, 0x35, 0x0c,
     0x35, 0x03, 0x19, 0x01, 0x00, 0x35, 0x05, 0x19, 0x00, 0x03, 0x08, 0x09, 0x00))
_MDR_UUID = SERVICE_UUIDS[0][0]


def test_get_backend_returns_registered() -> None:
    assert get_backend('rfcomm') is RFCOMMTransport


def test_get_backend_unknown() -> None:
    with pytest.raises(UnknownBackendError):
        get_backend('does-not-exist')


def test_rfcomm_is_available_returns_bool() -> None:
    assert isinstance(RFCOMMTransport.is_available(), bool)


def test_default_backend_is_registered(mocker: MockerFixture) -> None:
    mocker.patch.object(RFCOMMTransport, 'is_available', return_value=True)
    assert default_backend() is RFCOMMTransport


def test_default_backend_unsupported_platform(mocker: MockerFixture) -> None:
    for backend in (RFCOMMTransport, IOBluetoothTransport, WinRTTransport, BleakTransport):
        mocker.patch.object(backend, 'is_available', return_value=False)
    with pytest.raises(UnsupportedPlatform):
        default_backend()


def _mock_l2cap(mocker: MockerFixture,
                response: bytes = _SDP_RESPONSE,
                *,
                connect_error: bool = False) -> Mock:
    mocker.patch('mdrtool.transport.socket.AF_BLUETOOTH', 31, create=True)
    mocker.patch('mdrtool.transport.socket.BTPROTO_L2CAP', 0, create=True)
    sock: Mock = mocker.Mock()
    mocker.patch('mdrtool.transport.socket.socket', return_value=sock)
    loop = mocker.Mock()
    loop.sock_connect = mocker.AsyncMock(side_effect=OSError if connect_error else None)
    loop.sock_sendall = mocker.AsyncMock()
    loop.sock_recv = mocker.AsyncMock(return_value=response)
    mocker.patch('mdrtool.transport.asyncio.get_running_loop', return_value=loop)
    return sock


@pytest.mark.asyncio
async def test_discover_service_channel_base_not_implemented() -> None:
    with pytest.raises(NotImplementedError):
        await Transport.discover_service_channel('AA:BB:CC:DD:EE:FF', 'uuid')


@pytest.mark.asyncio
async def test_rfcomm_connect(mocker: MockerFixture) -> None:
    mocker.patch('mdrtool.transport.socket.AF_BLUETOOTH', 31, create=True)
    mocker.patch('mdrtool.transport.socket.BTPROTO_RFCOMM', 3, create=True)
    sock = mocker.Mock()
    mocker.patch('mdrtool.transport.socket.socket', return_value=sock)
    loop = mocker.Mock()
    loop.sock_connect = mocker.AsyncMock()
    mocker.patch('mdrtool.transport.asyncio.get_running_loop', return_value=loop)
    transport = await RFCOMMTransport.connect('AA:BB:CC:DD:EE:FF', 5)
    assert isinstance(transport, RFCOMMTransport)
    sock.setblocking.assert_called_once_with(False)
    loop.sock_connect.assert_awaited_once_with(sock, ('AA:BB:CC:DD:EE:FF', 5))


@pytest.mark.asyncio
async def test_discover_service_channel(mocker: MockerFixture) -> None:
    _mock_l2cap(mocker)
    channel = await RFCOMMTransport.discover_service_channel('AA:BB:CC:DD:EE:FF', _MDR_UUID)
    assert channel == 9


@pytest.mark.asyncio
async def test_discover_service_channel_connect_error(mocker: MockerFixture) -> None:
    sock = _mock_l2cap(mocker, connect_error=True)
    assert await RFCOMMTransport.discover_service_channel('AA:BB:CC:DD:EE:FF', _MDR_UUID) is None
    sock.close.assert_called_once_with()


@pytest.mark.asyncio
async def test_discover_channel_returns_first_match(mocker: MockerFixture) -> None:
    _mock_l2cap(mocker)
    assert await RFCOMMTransport.discover_channel('AA:BB:CC:DD:EE:FF') == (9, SERVICE_UUIDS[0][1])


@pytest.mark.asyncio
async def test_discover_channel_absent(mocker: MockerFixture) -> None:
    _mock_l2cap(mocker, bytes((0x07, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00)))
    assert await RFCOMMTransport.discover_channel('AA:BB:CC:DD:EE:FF') is None


@pytest.mark.asyncio
async def test_rfcomm_socket_io() -> None:
    local, remote = socket.socketpair()
    local.setblocking(False)
    transport = RFCOMMTransport(local)
    try:
        remote.sendall(b'data')
        assert await transport.recv(16, 2.0) == b'data'
        await transport.send(b'xy')
        assert remote.recv(16) == b'xy'
    finally:
        await transport.close()
        remote.close()


@pytest.mark.asyncio
async def test_rfcomm_recv_timeout() -> None:
    local, remote = socket.socketpair()
    local.setblocking(False)
    transport = RFCOMMTransport(local)
    try:
        assert await transport.recv(16, 0.05) == b''
    finally:
        await transport.close()
        remote.close()


_MANAGED_OBJECTS = {
    '/org/bluez/hci0': {
        'org.bluez.Adapter1': {}
    },
    '/org/bluez/hci0/dev_ult': {
        'org.bluez.Device1': {
            'Connected': ('b', True),
            'Address': ('s', 'A8:E6:E8:67:72:56'),
            'UUIDs': ('as', [_MDR_UUID]),
        },
    },
    '/org/bluez/hci0/dev_mouse': {
        'org.bluez.Device1': {
            'Connected': ('b', True),
            'Address': ('s', 'D5:26:FC:FB:5A:C7'),
            'UUIDs': ('as', ['00001812-0000-1000-8000-00805f9b34fb']),
        },
    },
    '/org/bluez/hci0/dev_off': {
        'org.bluez.Device1': {
            'Connected': ('b', False),
            'Address': ('s', 'AC:80:0A:1B:5A:09'),
            'UUIDs': ('as', [_MDR_UUID]),
        },
    },
}


@pytest.mark.asyncio
async def test_connected_addresses(mocker: MockerFixture) -> None:
    connection = mocker.Mock()
    connection.send_and_get_reply.return_value = mocker.Mock(body=[_MANAGED_OBJECTS])
    mocker.patch('mdrtool.transport.open_dbus_connection', return_value=connection)
    assert await RFCOMMTransport.connected_addresses() == ('A8:E6:E8:67:72:56',)
    connection.close.assert_called_once_with()


@pytest.mark.asyncio
async def test_connected_addresses_dbus_unavailable(mocker: MockerFixture) -> None:
    mocker.patch('mdrtool.transport.open_dbus_connection', side_effect=OSError)
    assert await RFCOMMTransport.connected_addresses() == ()


@pytest.mark.asyncio
async def test_connected_addresses_base_scans_sony_audio(mocker: MockerFixture) -> None:
    def advertisement(data: dict[int, bytes]) -> tuple[None, Mock]:
        return None, mocker.Mock(manufacturer_data=data)

    discover = mocker.patch('mdrtool.transport.BleakScanner.discover',
                            new=mocker.AsyncMock(
                                return_value={
                                    'BB:00:00:00:00:02': advertisement({0x012D: b'\x04\x00\x02'}),
                                    'AA:00:00:00:00:01': advertisement({0x012D: b'\x04\x00\x01'}),
                                    'CC:00:00:00:00:03': advertisement({0x012D: b'\x0a\x00'}),
                                    'DD:00:00:00:00:04': advertisement({0x004C: b'\x04\x00'}),
                                }))
    assert await Transport.connected_addresses() == ('AA:00:00:00:00:01', 'BB:00:00:00:00:02')
    discover.assert_awaited_once()


def test_default_backend_prefers_registration_order(mocker: MockerFixture) -> None:
    mocker.patch.object(RFCOMMTransport, 'is_available', return_value=False)
    assert default_backend() is BleakTransport
    assert get_backend('bleak').protocols == frozenset({'gatt'})


def _mock_bleak(mocker: MockerFixture,
                *,
                length: bytes | Exception = b'\x00\x05',
                service: object = 'service') -> tuple[Mock, Mock]:
    client = mocker.Mock()
    client.connect = mocker.AsyncMock()
    client.disconnect = mocker.AsyncMock()
    client.services.get_service.return_value = service
    client.read_gatt_char = mocker.AsyncMock(side_effect=[length])
    client.start_notify = mocker.AsyncMock()
    client.write_gatt_char = mocker.AsyncMock()
    factory = mocker.patch('mdrtool.transport.BleakClient', return_value=client)
    return factory, client


@pytest.mark.asyncio
async def test_bleak_connect_and_io(mocker: MockerFixture) -> None:
    factory, client = _mock_bleak(mocker)
    assert await BleakTransport.discover_channel('AA:BB:CC:DD:EE:FF') == (0, 2)
    assert BleakTransport.is_available()
    transport = await BleakTransport.connect('AA:BB:CC:DD:EE:FF', 0)
    assert factory.call_args.kwargs['services'] == ('5b833e20-6bc7-4802-8e9a-723ceca4bd8f',)
    client.read_gatt_char.assert_awaited_once_with('5b833c91-6bc7-4802-8e9a-723ceca4bd8f')
    assert client.start_notify.await_args.args[0] == '5b833c61-6bc7-4802-8e9a-723ceca4bd8f'
    notify = client.start_notify.await_args.args[1]
    notify(None, bytearray(b'abc'))
    assert await transport.recv(2) == b'ab'
    assert await transport.recv(16) == b'c'
    assert await transport.recv(16, 0.01) == b''
    await transport.send(bytes(12))
    assert [len(c.args[1]) for c in client.write_gatt_char.await_args_list] == [5, 5, 2]
    assert all(
        c.args[0] == '5b833c60-6bc7-4802-8e9a-723ceca4bd8f' and c.kwargs == {'response': False}
        for c in client.write_gatt_char.await_args_list)
    factory.call_args.args[1](client)
    assert await transport.recv(16) == b''
    await transport.close()
    client.disconnect.assert_awaited_once_with()


@pytest.mark.parametrize('length', [b'\x00\x00', BleakError('missing')])
@pytest.mark.asyncio
async def test_bleak_default_write_length(mocker: MockerFixture, length: bytes | Exception) -> None:
    _, client = _mock_bleak(mocker, length=length)
    transport = await BleakTransport.connect('AA:BB:CC:DD:EE:FF', 0)
    await transport.send(bytes(20))
    assert [len(c.args[1]) for c in client.write_gatt_char.await_args_list] == [17, 3]


@pytest.mark.asyncio
async def test_bleak_missing_service(mocker: MockerFixture) -> None:
    _, client = _mock_bleak(mocker, service=None)
    with pytest.raises(ConnectionError, match='does not expose'):
        await BleakTransport.connect('AA:BB:CC:DD:EE:FF', 0)
    client.disconnect.assert_awaited_once_with()


class _FakeNSObject:
    @classmethod
    def alloc(cls) -> Self:
        return cls()

    def init(self) -> Self:
        return self


def _fake_modules(mocker: MockerFixture, modules: dict[str, Mock]) -> None:
    real = importlib.import_module
    mocker.patch('mdrtool.transport.importlib.import_module',
                 side_effect=lambda name: modules[name] if name in modules else real(name))


def _mock_iobluetooth(mocker: MockerFixture,
                      *,
                      device: object = True,
                      open_status: int = 0) -> tuple[Mock, Mock]:
    io_bluetooth = mocker.Mock()
    rfcomm = mocker.Mock()
    rfcomm.getMTU.return_value = 4
    rfcomm.writeSync_length_.return_value = 0
    paired = mocker.Mock()
    paired.openRFCOMMChannelSync_withChannelID_delegate_.return_value = (open_status, rfcomm)
    paired.addressString.return_value = 'aa-bb-cc-dd-ee-ff'
    other = mocker.Mock()
    other.getServiceRecordForUUID_.return_value = None
    io_bluetooth.IOBluetoothDevice.deviceWithAddressString_.return_value = (paired
                                                                            if device else None)
    io_bluetooth.IOBluetoothDevice.pairedDevices.return_value = [paired, other]
    foundation = mocker.Mock(NSObject=_FakeNSObject)
    _fake_modules(mocker, {'Foundation': foundation, 'IOBluetooth': io_bluetooth})
    return paired, rfcomm


@pytest.mark.asyncio
async def test_iobluetooth_connect_and_io(mocker: MockerFixture) -> None:
    paired, rfcomm = _mock_iobluetooth(mocker)
    transport = await IOBluetoothTransport.connect('AA:BB:CC:DD:EE:FF', 9)
    importlib.import_module(
        'IOBluetooth').IOBluetoothDevice.deviceWithAddressString_.assert_called_with(
            'AA-BB-CC-DD-EE-FF')
    delegate = paired.openRFCOMMChannelSync_withChannelID_delegate_.call_args.args[2]
    assert await transport.recv(16, 0.02) == b''
    delegate.rfcommChannelData_data_length_(None, b'abcd', 3)
    assert await transport.recv(2) == b'ab'
    assert await transport.recv(16) == b'c'
    await transport.send(bytes(6))
    assert [c.args[1] for c in rfcomm.writeSync_length_.call_args_list] == [4, 2]
    delegate.rfcommChannelClosed_(None)
    assert await transport.recv(16) == b''
    run_until = importlib.import_module('Foundation').NSRunLoop.currentRunLoop.return_value
    run_until.runUntilDate_.reset_mock()
    await transport.close()
    rfcomm.closeChannel.assert_called_once_with()
    run_until.runUntilDate_.assert_not_called()


@pytest.mark.asyncio
async def test_iobluetooth_connect_retries_busy_channel(mocker: MockerFixture,
                                                        monkeypatch: pytest.MonkeyPatch) -> None:
    paired, rfcomm = _mock_iobluetooth(mocker)
    paired.openRFCOMMChannelSync_withChannelID_delegate_.side_effect = [(-0x1FFFFD44, None),
                                                                        (0, rfcomm)]
    monkeypatch.setattr(IOBluetoothTransport, 'open_retry_delay', 0)
    transport = await IOBluetoothTransport.connect('AA:BB:CC:DD:EE:FF', 9)
    assert isinstance(transport, IOBluetoothTransport)
    assert paired.openRFCOMMChannelSync_withChannelID_delegate_.call_count == 2


@pytest.mark.asyncio
async def test_iobluetooth_close_waits_for_callback(mocker: MockerFixture) -> None:
    paired, rfcomm = _mock_iobluetooth(mocker)
    transport = await IOBluetoothTransport.connect('AA:BB:CC:DD:EE:FF', 9)
    delegate = paired.openRFCOMMChannelSync_withChannelID_delegate_.call_args.args[2]
    foundation = importlib.import_module('Foundation')
    foundation.NSRunLoop.currentRunLoop.return_value.runUntilDate_.side_effect = (
        lambda _: delegate.rfcommChannelClosed_(None))
    await transport.close()
    rfcomm.closeChannel.assert_called_once_with()
    assert delegate.closed
    foundation.NSRunLoop.currentRunLoop.return_value.runUntilDate_.assert_called_once()


@pytest.mark.asyncio
async def test_iobluetooth_write_error(mocker: MockerFixture) -> None:
    _, rfcomm = _mock_iobluetooth(mocker)
    rfcomm.writeSync_length_.return_value = -0x1FFFFD44
    transport = await IOBluetoothTransport.connect('AA:BB:CC:DD:EE:FF', 9)
    with pytest.raises(ConnectionError, match=r'write failed \(IOReturn 0xe00002bc\)'):
        await transport.send(b'x')


@pytest.mark.asyncio
async def test_iobluetooth_close_times_out_without_callback(
        mocker: MockerFixture, monkeypatch: pytest.MonkeyPatch) -> None:
    _, rfcomm = _mock_iobluetooth(mocker)
    monkeypatch.setattr(IOBluetoothTransport, 'close_wait', 0.02)
    transport = await IOBluetoothTransport.connect('AA:BB:CC:DD:EE:FF', 9)
    await transport.close()
    rfcomm.closeChannel.assert_called_once_with()
    importlib.import_module(
        'Foundation').NSRunLoop.currentRunLoop.return_value.runUntilDate_.assert_called()


@pytest.mark.asyncio
async def test_iobluetooth_connect_tries_at_least_once(mocker: MockerFixture,
                                                       monkeypatch: pytest.MonkeyPatch) -> None:
    paired, _ = _mock_iobluetooth(mocker, open_status=1)
    monkeypatch.setattr(IOBluetoothTransport, 'open_attempts', 0)
    with pytest.raises(ConnectionError, match='failed'):
        await IOBluetoothTransport.connect('AA:BB:CC:DD:EE:FF', 9)
    paired.openRFCOMMChannelSync_withChannelID_delegate_.assert_called_once()


@pytest.mark.asyncio
async def test_iobluetooth_connect_errors(mocker: MockerFixture,
                                          monkeypatch: pytest.MonkeyPatch) -> None:
    paired, _ = _mock_iobluetooth(mocker, open_status=-0x1FFFFD44)
    monkeypatch.setattr(IOBluetoothTransport, 'open_retry_delay', 0)
    with pytest.raises(ConnectionError, match=r'failed \(IOReturn 0xe00002bc\)'):
        await IOBluetoothTransport.connect('AA:BB:CC:DD:EE:FF', 9)
    assert paired.openRFCOMMChannelSync_withChannelID_delegate_.call_count == 3
    _mock_iobluetooth(mocker, device=False)
    with pytest.raises(ConnectionError, match='not a known'):
        await IOBluetoothTransport.connect('AA:BB:CC:DD:EE:FF', 9)


@pytest.mark.parametrize(('record_result', 'expected'), [((0, 9), (9, SERVICE_UUIDS[0][1])),
                                                         ((1, 9), None), (None, None)])
@pytest.mark.asyncio
async def test_iobluetooth_discover_channel(mocker: MockerFixture, record_result: object,
                                            expected: tuple[int, int] | None) -> None:
    paired, _ = _mock_iobluetooth(mocker)
    if record_result is None:
        paired.getServiceRecordForUUID_.return_value = None
    else:
        paired.getServiceRecordForUUID_.return_value.getRFCOMMChannelID_.return_value = (
            record_result)
    assert await IOBluetoothTransport.discover_channel('AA:BB:CC:DD:EE:FF') == expected


@pytest.mark.asyncio
async def test_iobluetooth_connected_addresses(mocker: MockerFixture) -> None:
    paired, _ = _mock_iobluetooth(mocker)
    disconnected = mocker.Mock()
    disconnected.isConnected.return_value = False
    devices = importlib.import_module('IOBluetooth').IOBluetoothDevice
    devices.pairedDevices.return_value = [paired, disconnected]
    assert await IOBluetoothTransport.connected_addresses() == ('AA:BB:CC:DD:EE:FF',)
    devices.pairedDevices.return_value = None
    assert await IOBluetoothTransport.connected_addresses() == ()


@pytest.mark.parametrize(('backend', 'platform', 'spec', 'expected'),
                         [('iobluetooth', 'darwin', object(), True),
                          ('iobluetooth', 'darwin', None, False),
                          ('iobluetooth', 'linux', object(), False),
                          ('winrt', 'win32', object(), True), ('winrt', 'win32', None, False),
                          ('winrt', 'linux', object(), False)])
def test_native_rfcomm_is_available(mocker: MockerFixture, backend: str, platform: str,
                                    spec: object, *, expected: bool) -> None:
    mocker.patch('mdrtool.transport.sys.platform', platform)
    mocker.patch('mdrtool.transport.importlib.util.find_spec', return_value=spec)
    assert get_backend(backend).is_available() is expected
    assert get_backend(backend).protocols == frozenset({'rfcomm'})


def _mock_winrt(mocker: MockerFixture, *, device: bool = True) -> tuple[Mock, Mock]:
    bluetooth = mocker.Mock()
    sockets = mocker.Mock()
    streams = mocker.Mock()
    mdr = mocker.Mock()
    mdr.service_id.uuid = _MDR_UUID.lower()
    mdr.get_sdp_raw_attributes_async = mocker.AsyncMock(return_value=mocker.Mock(
        has_key=mocker.Mock(return_value=True), lookup=mocker.Mock(return_value=_SDP_RESPONSE[7:])))
    other = mocker.Mock()
    other.service_id.uuid = '00001101-0000-1000-8000-00805f9b34fb'
    other.get_sdp_raw_attributes_async = mocker.AsyncMock(return_value=mocker.Mock(
        has_key=mocker.Mock(return_value=False)))
    remote = mocker.Mock()
    remote.get_rfcomm_services_async = mocker.AsyncMock(return_value=mocker.Mock(
        services=[other, mdr]))
    bluetooth.BluetoothDevice.from_bluetooth_address_async = mocker.AsyncMock(
        return_value=remote if device else None)
    sock = sockets.StreamSocket.return_value
    sock.connect_async = mocker.AsyncMock()
    writer = streams.DataWriter.return_value
    writer.store_async = mocker.AsyncMock()
    _fake_modules(
        mocker, {
            'winrt.windows.devices.bluetooth': bluetooth,
            'winrt.windows.networking.sockets': sockets,
            'winrt.windows.storage.streams': streams
        })
    return sock, writer


@pytest.mark.asyncio
async def test_winrt_connect_and_io(mocker: MockerFixture) -> None:
    sock, writer = _mock_winrt(mocker)
    loop = asyncio.get_running_loop()
    first: asyncio.Future[bytes] = loop.create_future()
    second: asyncio.Future[bytes] = loop.create_future()
    sock.input_stream.read_async = mocker.Mock(side_effect=[first, second])
    transport = await WinRTTransport.connect('AA:BB:CC:DD:EE:FF', 9)
    bluetooth = importlib.import_module('winrt.windows.devices.bluetooth')
    bluetooth.BluetoothDevice.from_bluetooth_address_async.assert_awaited_with(0xAABBCCDDEEFF)
    remote = bluetooth.BluetoothDevice.from_bluetooth_address_async.return_value
    mdr = remote.get_rfcomm_services_async.return_value.services[1]
    assert sock.connect_async.await_args.args[:2] == (mdr.connection_host_name,
                                                      mdr.connection_service_name)
    assert await transport.recv(16, 0.01) == b''
    first.set_result(b'abc')
    assert await transport.recv(2) == b'ab'
    assert await transport.recv(16) == b'c'
    assert sock.input_stream.read_async.call_count == 1
    await transport.send(b'xy')
    writer.write_bytes.assert_called_once_with(b'xy')
    assert await transport.recv(16, 0.01) == b''
    await transport.close()
    await asyncio.sleep(0)
    assert second.cancelled()
    sock.close.assert_called_once_with()


@pytest.mark.asyncio
async def test_winrt_close_without_pending_read(mocker: MockerFixture) -> None:
    sock, _ = _mock_winrt(mocker)
    transport = await WinRTTransport.connect('AA:BB:CC:DD:EE:FF', 9)
    await transport.close()
    sock.close.assert_called_once_with()


@pytest.mark.asyncio
async def test_winrt_connect_errors(mocker: MockerFixture) -> None:
    _mock_winrt(mocker)
    with pytest.raises(ConnectionError, match='no RFCOMM service on channel 3'):
        await WinRTTransport.connect('AA:BB:CC:DD:EE:FF', 3)
    _mock_winrt(mocker, device=False)
    with pytest.raises(ConnectionError, match='not a known'):
        await WinRTTransport.connect('AA:BB:CC:DD:EE:FF', 9)


@pytest.mark.asyncio
async def test_winrt_discover_service_channel(mocker: MockerFixture) -> None:
    _mock_winrt(mocker)
    assert await WinRTTransport.discover_channel('AA:BB:CC:DD:EE:FF') == (9, SERVICE_UUIDS[0][1])
    assert await WinRTTransport.discover_service_channel('AA:BB:CC:DD:EE:FF',
                                                         SERVICE_UUIDS[1][0]) is None
