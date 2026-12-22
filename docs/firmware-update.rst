.. _firmware-update-firmware-update-updt:

Firmware update (UPDT)
======================

Unverified against hardware; read from Sound Connect 13.4.0.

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
   * - **MTK / Airoha** (v2 types ``0x02``, ``0x04``–``0x06``; v1 update method ``0x2x``)
     - Airoha RACE FOTA on a **separate** RFCOMM channel (UUID
       ``8901dfa8-5c7e-4d8f-9f0c-c2b70683f5f0``) or GATT service
       ``dc405470-a351-4a59-97d8-2e2e3b207fbb``
     - capability, server lookup data, "update mode" switch
   * - **CSR** (v1 update method ``0x1x``)
     - Qualcomm GAIA (RFCOMM ``7B265B0E-2232-4D45-BEF4-BB8AE62F813D``; the library's SPP
       alternative ``00001101-…`` is never selected)
     - server lookup data, update mode
   * - **Music Center app** (v2 type ``0x07``)
     - not done by this app (``USING_MC_APP``)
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

v2 inquired types
-----------------

.. list-table::
   :header-rows: 1

   * - Type
     - Name
     - Announced function (table 1)
     - App mechanism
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

Function ``0x37`` ``FW_UPDATE_TANDEM_TRANSFER_USING_COMMON_TABLE`` exists but nothing in the app
references it. A device announcing only ``0x37`` therefore gets no update library and no update UI,
and any ``DATA_COMMON``/``LARGE_DATA_COMMON`` frame it sends is ACKed and dropped by the app
(see :ref:`ble-and-other-transports.md <ble-and-other-transports-other-mdr-data-types>`).

After connecting, the app picks the first announced function in the order ``0x32``, ``0x34``,
``0x35``, ``0x36``, ``0x38``, ``0x30`` and sends ``UPDT_GET_CAPABILITY`` then ``UPDT_GET_PARAM``
for that type. The app maps the functions to the library type: any MTK function →
``MTK_TRANSFER_WO_DISCONNECTION``, ``0x30`` → ``TANDEM``, ``0x38`` → ``USING_MC_APP``.

.. _firmware-update-v2-messages:

v2 messages
-----------

``ED`` = ``EnableDisable`` (``00`` enable, ``01`` disable), ``OO`` = ``OnOffSettingValue`` (``00``
on, ``01`` off). Strings are ``u8 length | bytes``.

.. _firmware-update-capability:

Capability
~~~~~~~~~~

::

   GET: 30 | type                                                         type ∈ {02,04,05,06,07,10}
   RET: 31 | 02/04/05/07 | 03 | resumable ED | trueWireless ED | backgroundTransfer ED               (6 bytes)
   RET: 31 | 06 | 04 | resumable ED | trueWireless ED | backgroundTransfer ED | acCheckRequired ED     (7 bytes)
   RET: 31 | 10 | 04 | resumable ED | topology | backgroundTransfer ED | acCheckRequired ED            (7 bytes)

Byte 2 is ``numOfFeature``, the count of following bytes; the app requires ``03`` or ``04`` as
shown, and the length is ``byte2 + 3``. **Topology**: ``00`` single speaker, ``01`` TWS.

.. _firmware-update-status:

Status
~~~~~~

::

   GET:  32 | type                       type ∈ {02,04,05,06,07,10}
   RET:  33 | type | status              (3 bytes)
   SET:  34 | type | status              (3 bytes)
   NTFY: 35 | type | status              (3 bytes)

- MTK types and ``07``: *status* is ``ED``, the headphones' "FW update mode". SET is sent for
  ``02``, ``04``, ``05``, ``06``, ``10`` (``07`` is skipped) and the app waits for the matching
  **NTFY_STATUS** ``0x35``, not a RET.

- Type ``10`` RET/NTFY: *status* is the Tandem FOTA status; type ``10`` SET carries ``ED``. The app
  treats Tandem ``INVALID`` as "mode off", anything else as "on".

**Tandem FOTA status**: ``00`` INVALID, ``01`` IDLE, ``02`` NOT_READY, ``03`` DATA_RECEIVING,
``04`` UPDATING.

.. _firmware-update-parameters-server-lookup-data:

Parameters (server lookup data)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

   GET: 36 | type                                                          type ∈ {02,04,05,06,07,10}
   RET: 37 | type | categoryId str | serviceId str | nationCode str | language str | serialNumber str
             | batteryThreshold u8 | batteryThresholdInterrupt u8 | uniqueId str [| autoUpdate OO]

- ``autoUpdate`` is present only for type ``04``.

- Strings are at most 128 bytes; categoryId and serviceId must be non-empty.

- Thresholds are battery percentages 0–100: the minimum to start an update, and the level at which
  an update is interrupted.

- ``uniqueId`` is the device identifier the app uses for device binding.

.. _firmware-update-auto-update-type-04:

Auto update (type ``04``)
~~~~~~~~~~~~~~~~~~~~~~~~~

::

   SET:  38 | 04 | autoUpdate OO        (3 bytes)
   NTFY: 39 | 04 | autoUpdate OO        (3 bytes)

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

- Limits: fwVersion 1–32 bytes, fileName 1–32 bytes, fileCount 1–31, fileIndex 0–31 and
  < fileCount (a second check accepts fwVersion up to 128 bytes and up to 255 files).

- **macType**: ``00`` NONE (macLen ``00``), ``01`` MD5 (macLen ``20``, 32), ``02`` SHA1 (macLen
  ``28``, 40). The MAC is the file digest as an ASCII hex string from the server's metadata, hence
  32/40 bytes.

- The app sends one START_TRANSFER per file with ``fileIndex 0``, ``fileCount 1`` and that single
  file name; EXECUTE lists all files.

**Tandem FOTA command**: ``01`` ENTER_FW_UPDATE_MODE, ``02`` EXIT_FW_UPDATE_MODE, ``03``
START_TRANSFER, ``04`` FINISH_TRANSFER, ``05`` CANCEL_TRANSFER, ``06`` EXECUTE_FW_UPDATE.

**Tandem FOTA result**, with the results each command may return (the app narrows command 03 to
``00``–``04`` and command 06 to ``00``–``03`` and ``05``):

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

The app requires ``len == u32@6 + 10`` and length > 0. The message's data type is
``LARGE_DATA_MDR`` (allowed only on table 1). Each frame is still ACKed, but the sender waits 5000
ms per attempt and gives up after 2 resends, instead of 750 ms × 10. Chunks are at most
``maxPacketSize`` bytes, starting at the ``offset`` the device returned (resume).

.. _firmware-update-completion-message:

Completion message
~~~~~~~~~~~~~~~~~~

::

   3F | 10 | messageType | n u8 | n bytes          (≥ 5 bytes)

**Message type**: ``00`` NO_USE, ``01`` FW_UPDATE_COMPLETED. The app only checks the type, which
ends the install phase.

.. _firmware-update-v2-tandem-fota-sequence:

v2 Tandem FOTA sequence
-----------------------

A step succeeds only when every listed reply arrives within the timeout.

.. list-table::
   :header-rows: 1

   * - #
     - App sends
     - Success condition
     - Timeout
   * - 0
     - ``32 10``
     - ``33 10 status``
     - —
   * - 1
     - download metadata and files (below)
     -
     -
   * - 2
     - ``38 11 01``
     - ``39 11 01 00`` **and** ``35 10 01`` (IDLE)
     - 20 s
   * - 3
     - per file: ``38 12 03 …``
     - ``39 12 03 00 maxPacket offset`` **and** ``35 10 03`` (DATA_RECEIVING); result ``04`` = file
       already present, skip
     - 150 s
   * - 4
     - ``3E 12 offset len data`` repeatedly
     - each frame ACKed; abort if status leaves DATA_RECEIVING
     - 5 s/frame
   * - 5
     - ``38 11 04``
     - ``39 11 04 00`` **and** ``35 10 01`` (IDLE)
     - 20 s
   * - 6
     - ``38 13 06 fwVersion files…``
     - ``39 13 06 00 requiredTime`` **and** ``35 10 04`` (UPDATING)
     - 20 s
   * - 7
     - (wait)
     - ``3F 10 01 …``
     - 2 × requiredTime seconds

- Cancel during transfer: ``38 11 05`` (OK + IDLE, 20 s), then ``38 11 02`` (OK + status INVALID or
  NOT_READY, 20 s). Cancel during download: ``38 11 02`` only.

- ``35 10 01`` (IDLE) or ``35 10 02`` (NOT_READY) during download/transfer means the headphones
  cancelled.

- ENTER errors ``06``/``07`` are shown as "charge the device" / "battery hot".

.. _firmware-update-how-the-app-gets-firmware:

How the app gets firmware
-------------------------

1. Metadata URL: ``https://info.update.sony.net/<categoryId>/<serviceId>/info/info.xml``, with
   categoryId and serviceId from ``UPDT_RET_PARAM``.

2. The file is a header of ``key:value`` lines, a blank line, then the body. Header ``eaid``:
   ``ENC0001`` plain, ``ENC0002`` 3DES, ``ENC0003`` AES; ``daid``: ``HAS0001`` no digest,
   ``HAS0002`` MD5, ``HAS0003`` SHA-1; ``digest`` is checked over the body. The decryption and
   digest keys are embedded in the app and are not reproduced here.

3. The body is XML; the app selects the entry matching ``Model`` (model name), ``FirmwareVersion``
   (current), ``SerialNo`` and ``Nation``. The serial is replaced by a fixed value for
   ``WF-1000XM4``, ``LinkBuds`` and ``LinkBuds S``.

4. Each firmware file is then downloaded from the URL in the entry and checked against its size and
   digest; the digest string becomes the Tandem MAC.

The same lookup serves MTK and CSR devices; only the transfer differs. The downloaded firmware
image itself is a separate container, described in
:doc:`firmware-container.md <firmware-container>`; the app relays it unchanged and does not decrypt
it.

.. _firmware-update-v1-table-1:

v1 (table 1)
------------

::

   SET:  34 | 01 | status          status: 00 enable, 01 disable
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
     - i8 (signed)
   * - ``08``
     - BATTERY_POWER_THRESHOLD
     - u8 %
   * - ``09``
     - UPDATE_METHOD
     - u8 update method (below)
   * - ``0A``
     - BATTERY_POWER_THRESHOLD_FOR_INTERRUPTIONG_FW_UPDATE
     - u8 %
   * - ``0B``
     - UNIQUE_ID_FOR_DEVICE_BINDING
     - str

The app fetches ``02``–``06`` and switches update mode with ``34 01 00``/``34 01 01``. The frame is
sent as table-1 DATA and the call returns once it is sent; it does not wait for ``35 01 …``.
``35 01`` notifications only update the stored state. The CSR and MTK paths both switch update mode
this way. v1 support-function byte: ``FW_UPDATE`` ``0x30``.

**Update method**: high nibble = module (``0x00`` Tandem, ``0x10`` CSR, ``0x20`` MTK), low bits =
flags ``1`` resumable, ``2`` TWS, ``4`` background transfer:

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

Any other byte reads as ``TANDEM_METHOD``.

``requiredTime`` is in seconds: the timeout is ``2 × requiredTime`` and the progress bar advances by
1 % every ``requiredTime × 10`` ms (``requiredTime × 1000 / 100``). ``UPDT_NTFY_MESSAGE`` is
accepted on its type alone: the app requires length ``= n + 4`` and ``≥ 5`` (so ``n ≥ 1``; an
``n = 0`` message is rejected as invalid), only ``messageType`` is read, and the ``n`` trailing
bytes are never read.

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
       Connect rejects
   * - 3
     - Whether any device announces function ``0x37``
     - ``3E 0C 00 00 00 00 02 06 00 14 3C`` (``CONNECT_GET_SUPPORT_FUNCTION``, table 1)
     - a ``37 xx`` pair in ``07 00 n …`` → the device offers the common-table Tandem transfer,
       which no Sound Connect code can drive; absent → the function is unused on that model
