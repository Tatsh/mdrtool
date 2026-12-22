.. _firmware-update-firmware-update-updt:

Firmware update (UPDT)
======================

Unverified against hardware; read from Sound Connect 13.4.0. Class names are the obfuscated names
in that build.

UPDT is in **command table 1** (``DATA_MDR``, ``0x0C``), except ``UPDT_TRANSFER_DATA``, which goes
out as ``LARGE_DATA_MDR`` (``0x2C``, see ``docs/transport.md``). Three different update mechanisms
share the group:

.. list-table::
   :header-rows: 1

   * - Mechanism
     - How the image reaches the headphones
     - MDR's role
   * - **Tandem FOTA** (v2, inquired types ``0x10``–``0x13``)
     - over the MDR link itself, ``UPDT_TRANSFER_DATA`` in ``LARGE_DATA_MDR`` frames
     - everything
   * - **MTK / Airoha** (v2 types ``0x02``, ``0x04``–``0x06``; v1 ``UpdateMethod`` ``0x2x``)
     - Airoha RACE FOTA on a **separate** RFCOMM channel (UUID
       ``8901dfa8-5c7e-4d8f-9f0c-c2b70683f5f0``) or GATT service
       ``dc405470-a351-4a59-97d8-2e2e3b207fbb`` (``com.airoha.project.sony.AirohaFotaAdapterSony``)
     - capability, server lookup data, "update mode" switch
   * - **CSR** (v1 ``UpdateMethod`` ``0x1x``)
     - Qualcomm GAIA (``com.csr.gaia.library.GaiaLink``, RFCOMM
       ``7B265B0E-2232-4D45-BEF4-BB8AE62F813D``; the library's SPP alternative ``00001101-…`` is
       never selected, ``application/update/csr/v1``)
     - server lookup data, update mode
   * - **Music Center app** (v2 type ``0x07``)
     - not done by this app (``FwUpdateLibraryType.USING_MC_APP``)
     - capability, server lookup data only

The RACE and GAIA stacks are separate protocols, documented in
:ref:`ble-and-other-transports.md <ble-and-other-transports-airoha-race>` (RACE, including where
the MDR update-mode switch sits between RACE stages) and
:ref:`GAIA <ble-and-other-transports-csr-gaia>`.

.. _firmware-update-opcodes:

Opcodes
-------

.. list-table::
   :header-rows: 1

   * - Opcode
     - v2 table 1
     - v1 table 1
   * - ``0x30`` / ``0x31``
     - UPDT_GET / RET_CAPABILITY
     - —
   * - ``0x32`` / ``0x33``
     - UPDT_GET / RET_STATUS
     - —
   * - ``0x34`` / ``0x35``
     - UPDT_SET / NTFY_STATUS
     - UPDT_SET / NTFY_STATUS
   * - ``0x36`` / ``0x37``
     - UPDT_GET / RET_PARAM
     - UPDT_GET / RET_PARAM
   * - ``0x38`` / ``0x39``
     - UPDT_SET / NTFY_PARAM
     - —
   * - ``0x3E``
     - UPDT_TRANSFER_DATA (sent as ``LARGE_DATA_MDR``)
     - —
   * - ``0x3F``
     - UPDT_NTFY_MESSAGE
     - —

.. _firmware-update-v2-inquired-types-v2table1updtparamupdtinquiredtype:

v2 inquired types (``v2.table1.updt.param.UpdtInquiredType``)
-------------------------------------------------------------

.. list-table::
   :header-rows: 1

   * - Type
     - Name
     - Announced function (``v2.FunctionType``, table 1)
     - App mechanism (``kmp…model.updt.fwupdate.FwUpdateMethod``)
   * - ``0x02``
     - FW_UPDATE_MTK_TRANSFER_WO_DISCONNECTION
     - ``0x32``
     - MTK, transfer without disconnection
   * - ``0x04``
     - FW_UPDATE_MTK_TRANSFER_WO_DISCONNECTION_AUTO_UPDATE
     - ``0x34``
     - same, plus auto-update switch
   * - ``0x05``
     - FW_UPDATE_MTK_TRANSFER_WITH_REPAIR_MODE
     - ``0x35``
     - MTK with repair mode
   * - ``0x06``
     - FW_UPDATE_MTK_TRANSFER_WITH_AC_CONNECTION_CHECK
     - ``0x36``
     - MTK, needs charger connected
   * - ``0x07``
     - FW_UPDATE_USING_MC_APP
     - ``0x38``
     - handed off to Music Center
   * - ``0x10``
     - FW_UPDATE_TANDEM_PART1 (capability / status / param)
     - ``0x30`` FW_UPDATE_TANDEM
     - Tandem FOTA
   * - ``0x11``
     - FW_UPDATE_TANDEM_PART2 (mode / finish / cancel commands)
     - —
     - Tandem FOTA
   * - ``0x12``
     - FW_UPDATE_TANDEM_PART3 (start transfer, data)
     - —
     - Tandem FOTA
   * - ``0x13``
     - FW_UPDATE_TANDEM_PART4 (execute update)
     - —
     - Tandem FOTA

Function ``0x37`` ``FW_UPDATE_TANDEM_TRANSFER_USING_COMMON_TABLE`` exists in ``v2.FunctionType``
but nothing in the app references it (only the enum's own static initializer names it). A device
announcing only ``0x37`` therefore gets no update library from
``DeviceCapabilityTableset2Builder.d`` and no update UI, and any
``DATA_COMMON``/``LARGE_DATA_COMMON`` frame it sends is ACKed and dropped by the frame parser
(``zl0.f``, see
:ref:`ble-and-other-transports.md <ble-and-other-transports-other-mdr-data-types>`).

After connecting, the app picks the first announced function in the order ``0x32``, ``0x34``,
``0x35``, ``0x36``, ``0x38``, ``0x30`` and sends ``UPDT_GET_CAPABILITY`` then ``UPDT_GET_PARAM``
for that type (``hv/e.j0``, builders ``ve0/d.z`` and ``ve0/d.A``).
``DeviceCapabilityTableset2Builder.d`` maps the functions to the library type: any MTK function →
``MTK_TRANSFER_WO_DISCONNECTION``, ``0x30`` → ``TANDEM``, ``0x38`` → ``USING_MC_APP``.

.. _firmware-update-v2-messages:

v2 messages
-----------

Layouts come from the Java validators (``sn0.*``) and the KMP serializers/parsers (``xi0.*``,
``fj0.a`` reader); ``ED`` = ``EnableDisable`` (``00`` enable, ``01`` disable), ``OO`` =
``OnOffSettingValue`` (``00`` on, ``01`` off). Strings are ``u8 length | bytes``.

.. _firmware-update-capability:

Capability
~~~~~~~~~~

::

   GET: 30 | type                                                         type ∈ {02,04,05,06,07,10}
   RET: 31 | 02/04/05/07 | 03 | resumable ED | trueWireless ED | backgroundTransfer ED               (6 bytes)
   RET: 31 | 06 | 04 | resumable ED | trueWireless ED | backgroundTransfer ED | acCheckRequired ED     (7 bytes)
   RET: 31 | 10 | 04 | resumable ED | topology | backgroundTransfer ED | acCheckRequired ED            (7 bytes)

Byte 2 is ``numOfFeature``, the count of following bytes; the KMP parsers require ``03`` or ``04``
as shown (``xi0.c2``, ``q1``, ``w1``, ``e1``, ``k1``, ``i2``); Java checks ``length == byte2 + 3``
(``sn0.n``, ``sn0.o``, ``sn0.p``). **Topology** (``Topology``): ``00`` single speaker, ``01`` TWS.

.. _firmware-update-status:

Status
~~~~~~

::

   GET:  32 | type                       type ∈ {02,04,05,06,07,10}
   RET:  33 | type | status              (3 bytes)
   SET:  34 | type | status              (3 bytes)
   NTFY: 35 | type | status              (3 bytes)

- MTK types and ``07``: *status* is ``ED``, the headphones' "FW update mode" (``sn0.t``, ``sn0.j``;
  KMP ``UpdtRetMtk*Status``, ``UpdtNtfyMtk*Status``). SET is sent for ``02``, ``04``, ``05``,
  ``06``, ``10`` (``V2FwUpdateRepository.G0``; ``07`` is skipped) and the app waits for the
  matching **NTFY_STATUS** ``0x35``, not a RET (``V2FwUpdateRepository$setUpdateMode$bytes$1``).

- Type ``10`` RET/NTFY: *status* is ``TandemFotaStatus`` (``sn0.v``, ``sn0.l``, ``xi0.m2``,
  ``xi0.b1``); type ``10`` SET carries ``ED`` (``xi0.e3``). ``V2FwUpdateRepository.R0`` treats
  Tandem ``INVALID`` as "mode off", anything else as "on".

**TandemFotaStatus**: ``00`` INVALID, ``01`` IDLE, ``02`` NOT_READY, ``03`` DATA_RECEIVING, ``04``
UPDATING.

.. _firmware-update-parameters-server-lookup-data:

Parameters (server lookup data)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

   GET: 36 | type                                                          type ∈ {02,04,05,06,07,10}
   RET: 37 | type | categoryId str | serviceId str | nationCode str | language str | serialNumber str
             | batteryThreshold u8 | batteryThresholdInterrupt u8 | uniqueId str [| autoUpdate OO]

- ``autoUpdate`` is present only for type ``04`` (``sn0.s``, ``xi0.s1``).

- Strings are at most 128 bytes; Java requires categoryId and serviceId non-empty (``sn0.q.a.f``),
  KMP allows empty (``xi0.e2``, ``g1``, ``k2``, ``m1``, ``s1``, ``y1``).

- Thresholds are battery percentages 0–100: the minimum to start an update, and the level at which
  an update is interrupted (names from ``UpdtRet*Param`` ``toString``).

- ``uniqueId`` is the device identifier the app uses for device binding (logged as
  ``deviceUniqueId`` in ``hv/e``).

.. _firmware-update-auto-update-type-04:

Auto update (type ``04``)
~~~~~~~~~~~~~~~~~~~~~~~~~

::

   SET:  38 | 04 | autoUpdate OO        (3 bytes; xi0.q2, sn0.x)
   NTFY: 39 | 04 | autoUpdate OO        (3 bytes; xi0.n0, sn0.f)

UI: ``KmpFwAutoUpdateThirdLayerFragment`` (``V2FwUpdateRepository$setAutoUpdate$2``).

.. _firmware-update-tandem-fota-commands:

Tandem FOTA commands
~~~~~~~~~~~~~~~~~~~~

::

   SET:  38 | 11 | command                                                  (3 bytes)  command ∈ {01,02,04,05}
   NTFY: 39 | 11 | command | result                                         (4 bytes)

   SET:  38 | 12 | 03 | fwVersion str | fileIndex u8 | fileCount u8 | fileName str × fileCount | macType | macLen u8 | mac
   NTFY: 39 | 12 | 03 | result | maxPacketSize u32 | offset u32            (12 bytes)

   SET:  38 | 13 | 06 | fwVersion str | fileCount u8 | fileName str × fileCount
   NTFY: 39 | 13 | 06 | result | requiredTime u16 (seconds)                 (6 bytes)

Sources: ``sn0.y``/``xi0.y2`` (part 2), ``sn0.a0``/``xi0.c3`` (part 3), ``sn0.z``/``xi0.a3`` (part
4); notifications ``sn0.g``/``xi0.v0``, ``sn0.i``/``xi0.z0``, ``sn0.h``/``xi0.x0``.

- Limits (Java builders ``sn0.a0.b.h``, ``tn0.a``): fwVersion 1–32 bytes, fileName 1–32 bytes,
  fileCount 1–31, fileIndex 0–31 and < fileCount. KMP accepts fwVersion up to 128 bytes and up to
  255 files.

- **macType** (``MacType``): ``00`` NONE (macLen ``00``), ``01`` MD5 (macLen ``20``, 32), ``02``
  SHA1 (macLen ``28``, 40). The MAC is the file digest as an ASCII hex string from the server's
  metadata (``core.q.n``: ``rw.c.f81648e.getBytes()``), hence 32/40 bytes.

- The app sends one START_TRANSFER per file with ``fileIndex 0``, ``fileCount 1`` and that single
  file name (``core.q.q``, ``KmpTandemFotaGateway$sendStartTransfer$1$1``); EXECUTE lists all
  files.

**TandemFotaCommand**: ``01`` ENTER_FW_UPDATE_MODE, ``02`` EXIT_FW_UPDATE_MODE, ``03``
START_TRANSFER, ``04`` FINISH_TRANSFER, ``05`` CANCEL_TRANSFER, ``06`` EXECUTE_FW_UPDATE.

**TandemFotaResult**, with the results each command may return (``TandemFotaCommand`` static init;
KMP parsers narrow 03 to ``00``–``04`` and 06 to ``00``–``03``,``05``):

.. list-table::
   :header-rows: 1

   * - Byte
     - Result
     - 01
     - 02
     - 03
     - 04
     - 05
     - 06
   * - ``00``
     - OK
     - ✓
     - ✓
     - ✓
     - ✓
     - ✓
     - ✓
   * - ``01``
     - ERROR_OTHER_THAN_SPECIFIC_ERROR
     - ✓
     - ✓
     - ✓
     - ✓
     - ✓
     - ✓
   * - ``02``
     - ERROR_ILLEGAL_STATE
     - ✓
     - ✓
     - ✓
     - ✓
     - ✓
     - ✓
   * - ``03``
     - ERROR_ILLEGAL_ARGUMENTS
     - ✓
     - ✓
     - ✓
     - ✓
     - ✓
     - ✓
   * - ``04``
     - ERROR_NO_NEED_OF_DATA_TRANSFER
     -
     -
     - ✓
     -
     -
     -
   * - ``05``
     - ERROR_FIRMWARE_TRANSFER_INCOMPLETED
     -
     -
     -
     -
     -
     - ✓
   * - ``06``
     - ERROR_NEED_POWER_CABLE_CONNECTED_AND_ENOUGH_BATTERY
     - ✓
     -
     -
     -
     -
     -
   * - ``07``
     - ERROR_TEMPERATURE_IS_TOO_HIGH
     - ✓
     -
     -
     -
     -
     -

.. _firmware-update-transfer-data:

Transfer data
~~~~~~~~~~~~~

::

   3E | 12 | offset u32 | length u32 | data (length bytes)        total = length + 10

``sn0.c0`` (validator: ``len == u32@6 + 10``, length > 0) and ``xi0.i3``. The message's
``DataType`` is ``LARGE_DATA_MDR`` (``sn0.c0.b()``; KMP: ``TandemMdrPayloadKind.LargeData``, which
``TandemMdrTransportImpl.n`` only allows on table 1). Each frame is still ACKed, but the sender
waits 5000 ms per attempt and gives up after 2 resends, instead of 750 ms × 10 (``zl0/e.l`` →
``wl0/c.n``). Chunks are at most ``maxPacketSize`` bytes, starting at the ``offset`` the device
returned (resume) (``core.Transfer.d``).

.. _firmware-update-completion-message:

Completion message
~~~~~~~~~~~~~~~~~~

::

   3F | 10 | messageType | n u8 | n bytes          (≥ 5 bytes; sn0.d)

**MessageType**: ``00`` NO_USE, ``01`` FW_UPDATE_COMPLETED. The app only checks the type
(``p10/a``), which ends the install phase (``core.m.K``).

.. _firmware-update-v2-tandem-fota-sequence:

v2 Tandem FOTA sequence
-----------------------

From ``com.sony.songpal.mdr.j2objc.feature.fwupdate.tandem.core`` (``m`` is the state machine;
gateway ``KmpTandemFotaGateway`` → ``V2TandemFotaRepository``). A step succeeds only when every
listed reply arrives within the timeout.

.. list-table::
   :header-rows: 1

   * - #
     - App sends
     - Success condition
     - Timeout
     - Source
   * - 0
     - ``32 10``
     - ``33 10 status``
     - —
     - ``V2TandemFotaRepository.E0``
   * - 1
     - download metadata and files (below)
     -
     -
     - ``AutoMagicDownloadTask``
   * - 2
     - ``38 11 01``
     - ``39 11 01 00`` **and** ``35 10 01`` (IDLE)
     - 20 s
     - ``EnterFwUpdateMode``
   * - 3
     - per file: ``38 12 03 …``
     - ``39 12 03 00 maxPacket offset`` **and** ``35 10 03`` (DATA_RECEIVING); result ``04`` = file
       already present, skip
     - 150 s
     - ``StartTransfer``
   * - 4
     - ``3E 12 offset len data`` repeatedly
     - each frame ACKed; abort if status leaves DATA_RECEIVING
     - 5 s/frame
     - ``Transfer``
   * - 5
     - ``38 11 04``
     - ``39 11 04 00`` **and** ``35 10 01`` (IDLE)
     - 20 s
     - ``tw.i``
   * - 6
     - ``38 13 06 fwVersion files…``
     - ``39 13 06 00 requiredTime`` **and** ``35 10 04`` (UPDATING)
     - 20 s
     - ``core.c``
   * - 7
     - (wait)
     - ``3F 10 01 …``
     - 2 × requiredTime seconds
     - ``core.i.j``, ``core.m.K``

- Cancel during transfer: ``38 11 05`` (OK + IDLE, 20 s, ``tw.b``), then ``38 11 02`` (OK + status
  INVALID or NOT_READY, 20 s, ``tw.g``). Cancel during download: ``38 11 02`` only (``core.m.o``).

- ``35 10 01`` (IDLE) or ``35 10 02`` (NOT_READY) during download/transfer means the headphones
  cancelled (``core.m.C``).

- ENTER errors ``06``/``07`` are shown as "charge the device" / "battery hot" (``core.m.F``).

.. _firmware-update-how-the-app-gets-firmware:

How the app gets firmware
-------------------------

``com.sony.songpal.automagic`` (called from ``AutoMagicDownloadTask``, ``yt.k``):

1. Metadata URL: ``https://info.update.sony.net/<categoryId>/<serviceId>/info/info.xml``
   (``automagic.e.a``), with categoryId and serviceId from ``UPDT_RET_PARAM``.

2. The file is a header of ``key:value`` lines, a blank line, then the body (``automagic.e.d``,
   ``InformationHeader``). Header ``eaid``: ``ENC0001`` plain, ``ENC0002`` 3DES, ``ENC0003`` AES;
   ``daid``: ``HAS0001`` no digest, ``HAS0002`` MD5, ``HAS0003`` SHA-1; ``digest`` is checked over
   the body (``automagic.e.e``). The decryption and digest keys live in the app (``mh.c``,
   ``mh.e``) and are not reproduced here.

3. The body is XML; the app selects the entry matching ``Model`` (model name), ``FirmwareVersion``
   (current), ``SerialNo`` and ``Nation`` (``automagic.d.d``/``f``). The serial is replaced by a
   fixed value for ``WF-1000XM4``, ``LinkBuds`` and ``LinkBuds S`` (``automagic.a.e``).

4. Each firmware file is then downloaded from the URL in the entry and checked against its size and
   digest (``automagic.a.a``); the digest string becomes the Tandem MAC.

The same lookup serves MTK and CSR devices; only the transfer differs. The downloaded firmware
image itself is a separate container, described in
:doc:`firmware-container.md <firmware-container>`; the app relays it unchanged and does not decrypt
it.

.. _firmware-update-v1-table-1:

v1 (table 1)
------------

``v1.table1.param.UpdateInquiredType``; messages ``em0.s3`` (SET_STATUS), ``em0.k1`` (NTFY_STATUS),
``em0.j0`` (GET_PARAM), ``em0.x2`` (RET_PARAM, bodies ``gm0.s0``–``x0``); KMP ``hi0.*``,
``V1FwUpdateRepository``.

::

   SET:  34 | 01 | status          status: 00 enable, 01 disable (CommonStatus / ProtocolStatus)
   NTFY: 35 | 01 | status
   GET:  36 | type
   RET:  37 | type | value

.. list-table::
   :header-rows: 1

   * - Type
     - Name
     - RET value
   * - ``01``
     - FW_UPDATE_MODE
     - (status only)
   * - ``02``
     - CATEGORY_ID
     - str
   * - ``03``
     - SERVICE_ID
     - str
   * - ``04``
     - NATION_CODE
     - str
   * - ``05``
     - LANGUAGE
     - str
   * - ``06``
     - SERIAL_NUMBER
     - str
   * - ``07``
     - BLE_TX_POWER
     - i8 (signed, ``gm0.u0``)
   * - ``08``
     - BATTERY_POWER_THRESHOLD
     - u8 %
   * - ``09``
     - UPDATE_METHOD
     - u8 ``UpdateMethod``
   * - ``0A``
     - BATTERY_POWER_THRESHOLD_FOR_INTERRUPTIONG_FW_UPDATE
     - u8 %
   * - ``0B``
     - UNIQUE_ID_FOR_DEVICE_BINDING
     - str

``V1FwUpdateRepository`` fetches ``02``–``06`` and switches update mode with
``34 01 00``/``34 01 01`` (``Q`` → ``G0`` → ``F0`` → ``hi0.r0.b``). The frame is sent as table-1
DATA and ``Q`` returns once it is sent; it does not wait for ``35 01 …`` (``setFwUpdateMode$2``).
``35 01`` notifications only update the repository state (``B0``). The suspend variant ``S`` is a
no-op. Both the CSR (``am.b.f``) and MTK (``cm.f.c``) controllers use ``Q``. v1 support-function
byte: ``FW_UPDATE`` ``0x30`` (``v1.table1.param.FunctionType``).

**UpdateMethod** (``tandemfamily.mdr.param.UpdateMethod``): high nibble = module (``0x00`` Tandem,
``0x10`` CSR, ``0x20`` MTK), low bits = flags ``1`` resumable, ``2`` TWS, ``4`` background
transfer:

.. list-table::
   :header-rows: 1

   * - Byte
     - Name
   * - ``00``
     - TANDEM_METHOD
   * - ``10`` / ``11`` / ``12`` / ``13``
     - CSR / CSR_RESUMABLE / CSR_TWS / CSR_TWS_RESUMABLE
   * - ``20`` / ``21`` / ``23``
     - MTK / MTK_RESUMABLE / MTK_TWS_RESUMABLE
   * - ``25`` / ``27``
     - MTK_BACKGROUND_RESUMABLE / MTK_TWS_BACKGROUND_RESUMABLE

Any other byte reads as ``TANDEM_METHOD`` (``UpdateMethod.fromByteCode`` default).

``requiredTime`` is seconds: ``core.i.j`` schedules the timeout with ``TimeUnit.SECONDS``
(``2 × requiredTime``) and advances the progress bar by 1 % every ``requiredTime × 10`` ms
(``requiredTime × 1000 / 100``); ``core.c`` logs it as "requiredTime=… seconds".
``UPDT_NTFY_MESSAGE`` is accepted on its type alone: ``sn0.d`` requires length ``= n + 4`` and
``≥ 5`` (so ``n ≥ 1``; an ``n = 0`` message is rejected as invalid), ``p10/a`` reads only
``messageType``, and the ``n`` trailing bytes are never read.

.. _firmware-update-hardware-verification:

Hardware verification
---------------------

Firmware-only behaviour; frames per :doc:`transport.md <transport>`
(``3E | 0C | seq | len u32 BE | payload | sum | 3C``, sequence ``00`` shown).

.. list-table::
   :header-rows: 1

   * - #
     - What to verify
     - Frame to send
     - Outcome → meaning
   * - 1
     - Whether headphones accept ``UPDT_SET_STATUS`` for type ``07`` (the app never sends it)
     - ``3E 0C 00 00 00 00 03 34 07 00 4A 3C`` (``34 07 00``, enable)
     - ``35 07 00`` → accepted, the device enters "FW update mode" for the Music Center path; ACK
       only, or ``35 07 01`` → not accepted
   * - 2
     - Content of the ``n`` bytes after ``3F 10 01 n``
     - none: run a Tandem FOTA install (sequence above) and capture the ``3F`` frame
     - record the ``n`` bytes per model and firmware version; ``n = 0`` would be a frame Sound
       Connect rejects (``sn0.d``)
   * - 3
     - Whether any device announces function ``0x37``
     - ``3E 0C 00 00 00 00 02 06 00 14 3C`` (``CONNECT_GET_SUPPORT_FUNCTION``, table 1)
     - a ``37 xx`` pair in ``07 00 n …`` → the device offers the common-table Tandem transfer,
       which no Sound Connect code can drive; absent → the function is unused on that model
