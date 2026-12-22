.. _transport-transport-frames-tables-payloads:

Transport: frames, tables, payloads
===================================

Unverified against hardware; read from Sound Connect 13.4.0. Code references are the obfuscated
names in that build.

.. _transport-link:

Link
----

Classic Bluetooth RFCOMM (the app's ``TandemMdrTransportImpl``). BLE ("LE Audio", ``ble`` packages)
is a separate path not covered here.

.. _transport-frame:

Frame
-----

::

   0x3E | data type | seq | length (u32 BE) | payload | checksum | 0x3C

- **checksum**: sum of every byte from *data type* through the end of *payload*, mod 256
  (``mo0.f``, used by the writer ``bm0.b.e``).

- **escaping**: every byte between the markers (checksum included) that is ``0x3C``, ``0x3D`` or
  ``0x3E`` is sent as ``0x3D`` followed by the byte with bit 4 cleared: ``3D 2C``, ``3D 2D``,
  ``3D 2E`` (``mo0.b.a``, constants in ``bm0.e``). The receiver turns ``3D xx`` back into
  ``xx | 0x10`` (``mo0.b.b``).

- **seq**: 0 or 1. A data frame is acknowledged with an ACK carrying ``1 - seq`` (below). The app's
  ACK frames are the constants ``3E 01 00 00 00 00 00 01 3C`` and ``3E 01 01 00 00 00 00 02 3C``.

- Frames longer than the link MTU are written in pieces (``mo0.a.a``); the frame itself is
  unchanged.

``sony_mdr.py`` (``encode`` / ``decode``) implements this; ``sony_mdr.py self-test`` checks it
against the ACK constants above.

An ACK carries ``1 - seq`` of the frame it acknowledges (``mo0.d.a``), and the sender's next frame
uses the seq of the ACK it received (``wl0.c``). A data frame repeating the last seq is a
retransmission: ACK it again and drop it.

The RFCOMM service UUID **selects the protocol generation**:
``956C7B26-D49A-4BA8-B03F-B17D393CB6E2`` is v2 and ``96CC203E-5068-46AD-B32D-E316F5E069BA`` is v1
(``wl0.i``). The app checks for v2 first, so a device advertising both is treated as v2;
byte-reversed forms are accepted too. Look the channel up with SDP. Details and the BLE
alternative: :doc:`models.md <models>`,
:doc:`ble-and-other-transports.md <ble-and-other-transports>`.

.. _transport-data-types:

Data types
----------

``com.sony.songpal.tandemfamily.message.DataType`` (values partly shown by jadx as
``org.bson.BSON`` constants; resolved here):

.. list-table::
   :header-rows: 1

   * - Byte
     - Name
     - ACK required
   * - ``0x00``
     - DATA
     - yes
   * - ``0x01``
     - ACK
     - no
   * - ``0x02``
     - DATA_MC_NO1
     - yes
   * - ``0x0C``
     - **DATA_MDR**: command table 1
     - yes
   * - ``0x0D``
     - DATA_COMMON
     - yes
   * - ``0x0E``
     - **DATA_MDR_NO2**: command table 2
     - yes
   * - ``0x10``
     - SHOT
     - no
   * - ``0x1C``
     - SHOT_MDR
     - no
   * - ``0x1E``
     - SHOT_MDR_NO2
     - no
   * - ``0x2C``
     - LARGE_DATA_MDR
     - yes

Table-1 messages go out as ``DATA_MDR`` and table-2 messages as ``DATA_MDR_NO2`` (``gv/c.java``).

.. _transport-command-tables-and-protocol-versions:

Command tables and protocol versions
------------------------------------

There are two protocol generations (v1, v2) and, in each, two command tables, so four opcode tables
in all (``tandemfamily/message/mdr/v{1,2}/table{1,2}/Command.java``; full lists in
``reference/commands.json``). The device reports its protocol version and supported functions after
connecting (``CONNECT_GET_PROTOCOL_INFO`` = ``0x00``, ``CONNECT_GET_SUPPORT_FUNCTION`` = ``0x06``).

Opcodes come in families. For each feature group there is GET/RET/SET/NTFY of CAPABILITY, STATUS
and PARAM (and sometimes EXT_PARAM): the app sends GET and SET; the device answers GET with RET and
reports changes with NTFY. For example v2 table 1 ``SYSTEM``:

.. list-table::
   :header-rows: 1

   * - Opcode
     - Name
   * - ``0xF0`` / ``0xF1``
     - SYSTEM_GET / RET_CAPABILITY
   * - ``0xF2`` / ``0xF3`` / ``0xF4`` / ``0xF5``
     - SYSTEM_GET / RET / SET / NTFY_STATUS
   * - ``0xF6`` / ``0xF7`` / ``0xF8`` / ``0xF9``
     - SYSTEM_GET / RET / SET / NTFY_PARAM
   * - ``0xFA`` / ``0xFB`` / ``0xFC`` / ``0xFD``
     - SYSTEM_GET / RET / SET / NTFY_EXT_PARAM

Group bases, v2 table 1: CONNECT ``00``, COMMON ``10``, POWER ``20``, UPDT ``30``, LEA ``40``,
EQEBB ``50``, NCASM ``60``, SENSE ``70``, OPT ``80``, ALERT ``90``, PLAY ``A0``, SAR_AUTO_PLAY
``B0``, LOG ``C4``, GENERAL_SETTING ``D0``, AUDIO ``E0``, SYSTEM ``F0``. v2 table 2: CONNECT
``06``, POWER ``20``, PERI ``30``, VOICE_GUIDANCE ``40``, SAFE_LISTENING ``50``, LEA ``60``, PARTY
``70``, SYSTEM ``F0``. v1 table 1 differs (e.g. VPT ``40``, SPORTS ``B0``); v1 table 2 has
PERIPHERAL ``30``, VOICE_GUIDANCE ``40``.

.. _transport-payload:

Payload
-------

::

   opcode | inquired type | fields...

The *inquired type* selects the feature within the group (e.g. v2 ``SYSTEM`` type ``0x09`` is reset
settings). The types are the ``*InquiredType`` enums in ``reference/commands.json``. Some Java
enums were emptied by R8; their values survive in the Kotlin Multiplatform layer
(``mdr.kmp.tandem.command``, the ``kmp/...`` entries), and a few types are not fixed at all but
reported by the device in its support-function list (multipoint, see that document).

Field encodings: integers are big-endian; enums are one byte. Two common enums use ``0`` for the
enabled/on state (the reverse of a boolean):

.. list-table::
   :header-rows: 1

   * - Enum
     - 0
     - 1
   * - ``EnableDisable``
     - ENABLE
     - DISABLE
   * - ``OnOffSettingValue``
     - ON
     - OFF

.. _transport-test-placeholder-and-misspelt-opcodes:

Test, placeholder and misspelt opcodes
--------------------------------------

.. list-table::
   :header-rows: 1

   * - Table
     - Opcode
     - Name
     - What it is
   * - v1 table 1
     - ``0xFF``
     - TEST_COMMAND
     - ``FF | 05 | source | destination | major | minor`` (``em0/u3``): test command type ``05``
       ATCOMMAND (``TestCommandType``); source/destination ``TargetType`` ``00`` app, ``01``
       headphones or TWS master, ``02`` TWS slave; the app builds it with source ``00`` and a u8
       major/minor version
   * - v2 table 1
     - ``0x0F``
     - GET_TEST
     - accepted when the payload is at least ``0F | 01`` (``rn0/a``); no sender in the app
   * - v1/v2 table 1
     - ``0xD9``
     - GENERAL_SETTING_NTNY_PARAM
     - the GENERAL_SETTING notification, misspelt in the app (``NTNY`` for ``NTFY``);
       ``D9 | GsInquiredType | GsSettingType | …`` (``wm0/d``, ``fm0/d``); see
       :doc:`system-settings.md <system-settings>`
   * - all
     - ``0xFF``
     - UNKNOWN
     - not an opcode: what ``fromByteCode`` returns for a byte that matches no opcode
