from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from mdrtool.transport import (
    RfcommTransport,
    UnknownBackendError,
    available_backends,
    default_backend,
    get_backend,
)

if TYPE_CHECKING:
    from pytest_mock import MockerFixture


def test_get_backend_returns_registered() -> None:
    assert get_backend('rfcomm') is RfcommTransport


def test_get_backend_unknown() -> None:
    with pytest.raises(UnknownBackendError):
        get_backend('does-not-exist')


def test_rfcomm_is_available_returns_bool() -> None:
    assert isinstance(RfcommTransport.is_available(), bool)


def test_default_backend_is_registered() -> None:
    assert default_backend() in {get_backend(name) for name in available_backends()}


def test_discover_channel_requires_sdptool(mocker: MockerFixture) -> None:
    mocker.patch('mdrtool.transport.shutil.which', return_value=None)
    with pytest.raises(FileNotFoundError):
        RfcommTransport.discover_channel('AA:BB:CC:DD:EE:FF')


def test_discover_channel_parses_output(mocker: MockerFixture) -> None:
    mocker.patch('mdrtool.transport.shutil.which', return_value='/usr/bin/sdptool')
    mocker.patch('mdrtool.transport.sp.run',
                 return_value=mocker.Mock(stdout='Service Name: MDR\nChannel: 9\n'))
    assert RfcommTransport.discover_channel('AA:BB:CC:DD:EE:FF') == (9, 2)
