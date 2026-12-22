.. _multipoint-multipoint-issue-159:

Multipoint (issue #159)
=======================

Unverified against hardware; read from Sound Connect 13.4.0.

Multipoint (connection to two source devices, managing the paired-device list) lives in the
**peripheral** group of **command table 2**, so every message below is sent with data type
``DATA_MDR_NO2`` (``0x0E``). The app's implementation is the Kotlin Multiplatform
``V1MultipointRepository`` / ``V2MultipointRepository``
(``mdr.kmp.feature.tandem.repository.v{1,2}.multipoint``); the layouts are from its serializers and
parsers (v2 ``bj0``, v1 ``ji0``, read with the ``fj0.a`` reader). The messages the app sends are
also in ``reference/layouts.json``; the replies and notifications below are not.

.. _multipoint-opcodes-table-2-v1-and-v2-alike:

Opcodes (table 2, v1 and v2 alike)
----------------------------------

.. list-table::
   :header-rows: 1

   * - Opcode
     - Name
     - Opcode
     - Name
   * - ``0x30``
     - PERI_GET_CAPABILITY
     - ``0x31``
     - PERI_RET_CAPABILITY
   * - ``0x32``
     - PERI_GET_STATUS
     - ``0x33``
     - PERI_RET_STATUS
   * - ``0x34``
     - PERI_SET_STATUS
     - ``0x35``
     - PERI_NTFY_STATUS
   * - ``0x36``
     - PERI_GET_PARAM
     - ``0x37``
     - PERI_RET_PARAM
   * - ``0x38``
     - PERI_SET_PARAM
     - ``0x39``
     - PERI_NTFY_PARAM
   * - ``0x3C``
     - PERI_SET_EXTENDED_PARAM
     - ``0x3D``
     - PERI_NTFY_EXTENDED_PARAM

.. _multipoint-inquired-type:

Inquired type
-------------

v1 uses the fixed type ``0x01`` for everything below (``ji0`` serializers).

On v2 the type depends on which table-2 function the headphones announce in
``CONNECT_RET_SUPPORT_FUNCTION`` (``tandemfamily.message.mdr.v2.FunctionType``). The Java
``PeripheralInquiredType`` enum was emptied by R8, so the mapping comes from the call sites:

.. list-table::
   :header-rows: 1

   * - Type
     - Feature
     - Announced function (byte)
   * - ``0x00``
     - device list, classic BT
     - ``PAIRING_DEVICE_MANAGEMENT_CLASSIC_BT`` (``0x30``)
   * - ``0x01``
     - source switch
     - ``SOURCE_SWITCH_CONTROL`` (``0x31``)
   * - ``0x02``
     - device list with class of device
     - ``..._WITH_BLUETOOTH_CLASS_OF_DEVICE_CLASSIC_BT`` (``0x32``) or ``..._CLASSIC_LE``
       (``0x33``)
   * - ``0x03``
     - music hand-over
     - ``MUSIC_HAND_OVER_SETTING`` (``0x34``)
   * - ``0x04``
     - device list with class of device and disable reason
     - ``..._CLASSIC_BT_WITH_DISABLE_REASON`` (``0x35``) or ``..._CLASSIC_LE_WITH_DISABLE_REASON``
       (``0x36``)

For the device list the app sends ``30 | 00``, ``30 | 02`` or ``30 | 04`` according to the
announced function (``hv/e.java``, ``ve0/d.l/m/n``), then builds ``V2MultipointRepository`` with
the type byte echoed in the ``PERI_RET_CAPABILITY`` reply (``v2/multipoint/b.java``,
``bj0.c0.b()``). Every list/status message then uses that type, except that a type-``02``
repository also listens to ``0x35`` and ``0x3D`` with type ``00`` (``V2MultipointRepository.Q0``).
Source switch (``01``) and hand-over (``03``) are always those fixed types. The "Classic/LE
multipoint" flag is set when ``0x33`` is announced (``platform/.../bridge/d.java``).

.. _multipoint-capability:

Capability
----------

::

   GET: 30 | type
   RET: 31 | type | max paired (u8) | max connected (u8) | file transfer in multi-connection   (5 bytes)

- **file transfer** (``ProtocolPeripheralFileTransferInMultiConnection``): ``00`` possible, ``01``
  impossible.

- Parsers: v2 ``bj0.d0``, v1 ``ji0.p`` (type checked = ``01``). The app shows "Device 1 … N" slots
  for N = max connected (``MultipointShortcutView.p0``).

.. _multipoint-paired-device-list:

Paired-device list
------------------

::

   GET:          36 | type
   RET / NTFY:   37 or 39 | type | count (u8) | device × count | playback-right device (u8)

Device entry, by type:

::

   00 (v1 01):   BD address (17 ASCII) | connected status (u8) | name length (u8) | name
   02, 04:       BD address (17 ASCII) | connected status (u8) | class of device (u24 BE) | name length (u8) | name

- Parsers: v2 ``RET`` ``bj0.h0`` / ``j0`` / ``l0`` (types ``00`` / ``02`` / ``04``), ``NTFY``
  ``bj0.r`` / ``t`` / ``v``; entries ``bj0.b`` (classic) and ``bj0.d`` (with class of device). v1
  ``RET`` ``ji0.r``, ``NTFY`` ``ji0.j``, entry ``ji0.n``. All check the type byte, require the
  payload to end exactly after the playback-right byte, and reject a name longer than ``0x80``
  bytes. Strings are decoded as UTF-8 (``fj0.a.b``).

- **connected status**: ``00`` = paired but not connected (the app's "history" list); ``01``… =
  connected, and the value is the slot number. The app sorts connected devices by it and fills slot
  *i* with the device whose status is *i* (``V2MultipointRepository.T0``,
  ``MultipointShortcutView.k0``).

- **playback-right device**: the slot number of the device that has playback; the app compares it
  with each connected device's status (``MultipointShortcutView.p0``, ``multipoint/view/v.s0``) and
  marks the matching device "Audio is played back" (``MultiPoint_Talkback_Playing_Right``), or
  "Music playback is fixed to this device" (``MultiPoint_Talkback_Playing_fixed``) when source
  keeping is on. A value that matches no connected slot marks no device; the app's initial value is
  ``0`` (``jf0/e`` default constructor). Which value the headphones send while nothing plays: see
  :ref:`Hardware verification <multipoint-hardware-verification>`.

- **class of device**: the Bluetooth CoD. Type ``00`` has none; the app stores ``0xFFFFFF``
  (``jf0.c``). Connected devices with major class Computer (``CoD & 0x1F00 == 0x0100``) are
  reported to the app as computers (``V2MultipointRepository.d0``, ``gh0.a.f(computerList)``).

- Not-connected devices keep the order received. The parsers enforce no limit beyond the u8 count;
  the limits are the capability's max paired / max connected.

.. _multipoint-pairing-mode-make-the-headphones-discoverable-for-a-new-device:

Pairing mode (make the headphones discoverable for a new device)
----------------------------------------------------------------

::

   v2: 34 | type | bluetooth mode | enable/disable
   v1: 34 | 01   | bluetooth mode | status

- **bluetooth mode** (``ProtocolPeripheralBluetoothMode``, v1
  ``ProtocolPeripheralBluetoothModeStatus``): ``00`` normal, ``01`` inquiry scan (pairing).

- **enable/disable**: ``EnableDisable`` (``00`` enable, ``01`` disable; v1 ``ProtocolStatus``, same
  values).

The app's ``requestEnteringPairingMode`` sends ``01 | 00`` and ``requestLeavingPairingMode`` sends
``00 | 00`` (normal mode, enable); neither sends disable (``V2MultipointRepository.C/s``,
``V1MultipointRepository.C/s``).

The current mode comes back as:

::

   GET:                      32 | type
   RET / NTFY, type 00, 02:  33 or 35 | type | bluetooth mode | enable/disable                    (4 bytes)
   RET / NTFY, type 04:      33 or 35 | 04   | bluetooth mode | enable/disable | disable reason   (5 bytes)
   v1:                       33 or 35 | 01   | bluetooth mode | status                            (4 bytes)

Parsers: v2 ``bj0.r0`` / ``b0`` (type not checked) and ``bj0.q0`` / ``a0`` (type ``04``); v1
``ji0.t`` / ``l``.

Multipoint can be unavailable while another mode is active
(``ProtocolPeripheralManagementDisableReason``, type ``04`` only): ``00`` no reason, ``01`` speaker
add, ``02`` stereo pair, ``03`` party connect, ``04`` party-chain transmitter, ``05`` party-chain
receiver, ``06`` Auracast transmitter, ``07`` Auracast receiver.

.. _multipoint-connect-disconnect-unpair-a-paired-device:

Connect, disconnect, unpair a paired device
-------------------------------------------

::

   v2: 3C | type | action | BD address (17 ASCII bytes)
   v1: 3C | 01   | detail type (00 = CONNECTION_CONTROL) | action | BD address (17 ASCII bytes)

- **action** (``ProtocolPeripheralConnectionControlAction``): ``00`` disconnect, ``01`` connect,
  ``02`` unpair.

- **BD address**: the device address as text, exactly 17 bytes, ``"AA:BB:CC:DD:EE:FF"`` (the
  serializer throws otherwise).

.. _multipoint-results:

Results
-------

Results of connect / disconnect / unpair / pairing arrive only on ``PERI_NTFY_EXTENDED_PARAM``
(``0x3D``); ``0x35`` carries the mode only (above).

::

   v2: 3D | type | action | result | BD address (17 ASCII)                     (21 bytes, bj0.l)
   v1: 3D | 01   | detail type (00) | result | BD address (17 ASCII)           (21 bytes, ji0.h)

Result codes (``ProtocolPeripheralResult``, v1 ``ProtocolPeripheralResultType``, same values):

.. list-table::
   :header-rows: 1

   * - Code
     - Result
     - Code
     - Result
   * - ``00``
     - disconnection success
     - ``20``
     - unpairing success
   * - ``01``
     - disconnection error
     - ``21``
     - unpairing error
   * - ``02``
     - disconnection in progress
     - ``22``
     - unpairing in progress
   * - ``03``
     - disconnection busy
     - ``23``
     - unpairing busy
   * - ``10``
     - connection success
     - ``30``
     - pairing success
   * - ``11``
     - connection error
     - ``31``
     - pairing error
   * - ``12``
     - connection in progress
     - ``32``
     - pairing in progress
   * - ``13``
     - connection busy
     - ``33``
     - pairing busy

.. _multipoint-source-switching-and-music-hand-over-v2:

Source switching and music hand-over (v2)
-----------------------------------------

::

   3C | 01 | target BD address (17 ASCII)          switch playback to that device        (bj0.v0)
   3D | 01 | result | target BD address (17 ASCII) outcome of that switch                (bj0.n)
   36 | 01  ->  37 | 01 | source keeping            read source keeping                   (bj0.n0)
   38 | 01 | source keeping                         set source keeping                    (bj0.z0)
   39 | 01 | source keeping | result                source keeping changed                (bj0.x)
   36 | 03  ->  37 | 03 | on/off                    read music hand-over                  (bj0.f0)
   38 | 03 | on/off                                 set music hand-over between sources   (bj0.x0)
   39 | 03 | on/off                                 music hand-over changed               (bj0.p)

- **source keeping** and **on/off** are ``ProtocolOnOff``: ``00`` on, ``01`` off. The app maps
  ``00`` to ``isSourceKeepEnabled = true`` (``V2SourceSwitchControlRepository.v``, ``.E0``).

- **source keeping** is the app's **"fix playback device"**: while it is on, music playback stays
  on the device that holds the playback right instead of switching to whichever connected device
  starts playing (the switching described by ``Multipoint_Setting_Description_3``/``_4``). The UI
  strings (``res/values/strings.xml``) are ``MultiPoint_Menu_fix`` "Fixing playback device",
  ``MultiPoint_Menu_Unfixed`` "Unfixing", ``MultiPoint_Menu_Switch_the_sound_and_fix`` "Switch
  playback device and fix", and on success ``Msg_MultiPoint_fix_Success`` "Fixes the device to
  playback music to %s. The device is released from the fixed state when the device is
  disconnected." The message carries no address: it fixes the current playback-right device. App
  sequences (``multipoint/view/v.java``):

  - tap another connected device while fixed (``t0``): ``38 | 01 | 01`` (keeping off), then on
    success ``3C | 01 | address``;

  - "Switch playback device and fix" (``o0``): ``38 | 01 | 00`` (keeping on) if not yet on, then on
    success ``3C | 01 | address``;

  - "Unfixing" (``q0``): ``38 | 01 | 01``.

- A failed source-keeping change is reported with the **result** codes below and shown as
  ``Msg_MultiPoint_fix_Failed`` (``01``), ``..._fix_Failed_A2DP`` (``03``), ``..._fix_Failed_Call``
  / ``..._Cancel_fixation_Failed_Call`` (``02``), ``..._fix_Failed_Voice_assistant`` /
  ``..._Cancel_fixation_Failed_Voice_assistant`` (``04``) (``multipoint/view/v.a``).

- **result** (``ProtocolSourceSwitchControlResult``): ``00`` success, ``01`` fail, ``02`` fail (in
  a call), ``03`` fail (A2DP not connected), ``04`` fail (voice assistant has priority).

.. _multipoint-hardware-verification:

Hardware verification
---------------------

**Playback-right byte while no device plays.** The app's behaviour is fixed (any value that matches
no connected slot marks no device), but which value the firmware sends is not set by any app code.

1. Connect two source devices, stop playback on both, and wait for playback to idle.

2. Send the paired-device list request for the announced type, e.g. type ``00``: payload ``36 00``,
   frame ``3E 0E 00 00 00 00 02 36 00 46 3C`` (type ``02``: ``36 02``, frame
   ``3E 0E 00 00 00 00 02 36 02 48 3C``; type ``04``: ``36 04``, frame
   ``3E 0E 00 00 00 00 02 36 04 4A 3C``).

3. Read the last byte of the ``37`` reply.

.. list-table::
   :header-rows: 1

   * - Last byte
     - Meaning
   * - ``00``
     - ``00`` means "no device has playback"
   * - a connected slot (``01``…max connected)
     - the byte names the device that last held the playback right, even while idle

Repeat while one device streams to confirm the byte then equals that device's connected-status
value.
