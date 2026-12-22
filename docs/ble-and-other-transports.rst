.. _ble-and-other-transports-ble-and-other-transports:

BLE and other transports
========================

Unverified against hardware; read from Sound Connect 13.4.0. This document covers everything
Bluetooth in the APK **except** the classic
RFCOMM MDR link, which is in :doc:`transport.md <transport>`. Which model uses which protocol
family (and the CONNECT protocol-info / support-function layouts) is in :doc:`models.md <models>`;
the MDR side of firmware update is in :doc:`firmware-update.md <firmware-update>`.

.. _ble-and-other-transports-summary:

Summary
-------

.. list-table::
   :header-rows: 1

   * - Protocol / transport
     - Link
     - Used by Sound Connect for
     - Section
   * - MDR ("Tandem") over RFCOMM
     - BR/EDR RFCOMM
     - all headphone control
     - :doc:`transport.md <transport>`
   * - MDR over GATT ("BLE Tandem")
     - LE GATT, service ``5b833e20-…``
     - headphone control for LE Audio-paired devices
     - :ref:`BLE Tandem <ble-and-other-transports-ble-tandem-mdr-over-gatt>`
   * - Sony LE pairing / CTKD / name services
     - LE GATT, ``5b833e05/26/28-…``
     - BLE-assisted classic pairing
     - :ref:`Pairing services <ble-and-other-transports-sony-gatt-pairing-services>`
   * - LE Audio capability service
     - LE GATT, ``5b833e27-…``
     - LE Audio compatibility check before LEA pairing
     - :ref:`LE Audio <ble-and-other-transports-le-audio-specifics>`
   * - Airoha RACE + FOTA
     - BR/EDR RFCOMM UUID ``8901DFA8-…`` or LE GATT
     - firmware and voice-guidance update of Airoha/MTK-chip models
     - :ref:`Airoha RACE <ble-and-other-transports-airoha-race>`
   * - CSR GAIA + VM upgrade
     - BR/EDR RFCOMM, UUID ``7B265B0E-…``
     - firmware and voice-guidance update of CSR/Qualcomm-chip models
     - :ref:`GAIA <ble-and-other-transports-csr-gaia>`
   * - Sensor / AutoPlay GATT
     - LE GATT, ``45C93E07-…`` / ``F76ACB00-…``
     - head tracking IMU data, Sound AR AutoPlay
     - :ref:`Sensor and AutoPlay <ble-and-other-transports-sensor-and-autoplay-gatt-sound-ar-head-tracking>`
   * - Sony advertisements
     - LE advertising, company ID 0x012D
     - device discovery, transport selection
     - :ref:`Advertisements <ble-and-other-transports-sony-advertisements>`

.. _ble-and-other-transports-sony-gatt-uuid-family:

Sony GATT UUID family
---------------------

All Sony-defined GATT UUIDs share the base ``5b83xxxx-6bc7-4802-8e9a-723ceca4bd8f``: services are
``5b833eNN``, characteristics ``5b833cNN``, and ``5b830000-…`` is the ``UNKNOWN`` sentinel. The
library is shared with Sony's speaker/soundbar apps; Sound Connect only uses the rows marked
**used**.

.. _ble-and-other-transports-services:

Services
~~~~~~~~

``opt``: discovery tolerates unlisted characteristics in that service; for other services an
unlisted (``UNKNOWN``) characteristic or a characteristic not listed for that service fails
discovery (``UUID_MISMATCH``).

.. list-table::
   :header-rows: 1

   * - UUID (``5b83…``)
     - Name
     - opt
     - Used
     - Purpose
   * - ``3e00``
     - WIFI_CONNECTION_SERVICE
     -
     -
     - speaker Wi-Fi setup
   * - ``3e01``
     - BT_CONNECTION_SERVICE
     -
     -
     - speaker BT connection
   * - ``3e02``
     - BT_MULTI_AUDIO_SERVICE
     -
     -
     - speaker multi-speaker group
   * - ``3e03``
     - BT_BROADCAST_AUDIO_SERVICE
     -
     -
     - speaker broadcast group
   * - ``3e04``
     - NW_SETTING_WITH_EXT_APP_SERVICE
     -
     -
     - network setup via external app
   * - ``3e05``
     - BLUETOOTH_PAIRING_SERVICE
     -
     - **used**
     - BLE-assisted classic pairing
   * - ``3e06``
     - BLUETOOTH_IAP_CONNECTION_SERVICE
     -
     -
     - iAP connection
   * - ``3e07``
     - MODEL_INFORMATION_SERVICE
     -
     -
     - model features
   * - ``3e08``
     - WIFI_CONNECTION2_SERVICE
     -
     -
     - Wi-Fi setup v2
   * - ``3e09``
     - PARTY_CONNECT_SERVICE
     -
     -
     - Party Connect
   * - ``3e0a``
     - BLUETOOTH_IAP_CONNECTION_MC_SERVICE
     -
     -
     - iAP (Music Center)
   * - ``3e0b``
     - SSH_DEVICE_REGISTRATION
     - opt
     -
     - home theatre setup
   * - ``3e0c``
     - BLE_PAIRING_HBS_HPC_SERVICE
     -
     -
     - LE pairing, headband (HBS) headphones
   * - ``3e0d``
     - BLE_PAIRING_TWS_HPC_SERVICE
     -
     -
     - LE pairing, true-wireless (TWS) headphones
   * - ``3e0e``
     - SSH_WIFI_SHARING
     - opt
     -
     - home theatre Wi-Fi sharing
   * - ``3e0f``
     - SSH_TV_PRODUCT_CODE
     - opt
     -
     - home theatre
   * - ``3e10``
     - SSH_LAUNCH_TV_FUNCTION_SERVICE
     - opt
     -
     - home theatre
   * - ``3e20``
     - **TANDEM_V2_HPC_SERVICE**
     - opt
     - **used**
     - MDR over GATT for headphones
   * - ``3e21``
     - TANDEM_V2_MC_SERVICE
     - opt
     - write path only
     - Tandem v2, Music Center devices
   * - ``3e23``
     - TANDEM_V1_MC_SERVICE
     - opt
     -
     - Tandem v1, Music Center
   * - ``3e24``
     - TANDEM_V1_FIESTABLE_SERVICE
     - opt
     -
     - Tandem v1, Fiestable (party speakers)
   * - ``3e25``
     - TANDEM_SSH_SERVICE
     - opt
     -
     - Tandem, home theatre
   * - ``3e26``
     - BLUETOOTH_PAIRING_COMPLETE_NAME_SERVICE
     -
     - **used**
     - pairing + full (long) device name
   * - ``3e27``
     - LE_AUDIO_CAPABILITY_FOR_HPC
     -
     - **used**
     - LE Audio compatibility version
   * - ``3e28``
     - BLUETOOTH_CTKD_PAIRING
     -
     - **used**
     - cross-transport key derivation pairing
   * - ``3e29``
     - SOUND_CONNECT_TRIGGER_LE_PAIRING
     -
     -
     - ask device to start LE pairing
   * - ``3e30``
     - BLANC_FOTA_SERVICE
     -
     -
     - speaker firmware update ("BLANC"/"SSS" FOTA)

.. _ble-and-other-transports-characteristics:

Characteristics
~~~~~~~~~~~~~~~

Integers are big-endian. 20 bytes is the maximum length several characteristics accept.

.. list-table::
   :header-rows: 1

   * - UUID (``5b83…``)
     - Name
     - Services
     - Layout
   * - ``3c00``
     - CONNECTION_STATUS
     - 3e00, 3e08
     -
   * - ``3c01``
     - CONNECTION_CONTROL
     - 3e00, 3e08, 3e0e
     -
   * - ``3c02``
     - DMR_UUID
     - 3e00, 3e08
     -
   * - ``3c03``
     - SSID_INFORMATION
     - 3e00, 3e08, 3e0e
     -
   * - ``3c04``
     - PASSWORD_INFORMATION
     - 3e00, 3e08, 3e0e
     -
   * - ``3c05`` / ``3c06``
     - IPV4_ADDRESS / IPV6_ADDRESS
     - 3e00, 3e08
     -
   * - ``3c07``
     - KEY_INFORMATION
     - 3e08
     -
   * - ``3c10``
     - BLUETOOTH_CONNECTION
     - 3e01, 3e06, 3e0a
     -
   * - ``3c11``
     - BLUETOOTH_MODE
     - 3e01, 3e05, 3e26, 3e28
     - ``mode u8``: ``0x01`` INQUIRY_SCAN
   * - ``3c12``
     - BLUETOOTH_CONNECTION_STATUS
     - 3e06, 3e0a
     -
   * - ``3c13``
     - BLUETOOTH_MODE_STATUS
     - 3e05, 3e26, 3e28
     - ``status u8``: ``0x00`` SUCCESS, ``0x01`` FAIL
   * - ``3c14``
     - BLUETOOTH_FRIENDLY_NAME
     - 3e05
     - UTF-8 name, ≤ 20 bytes
   * - ``3c15``
     - BLUETOOTH_LE_MODE
     - 3e0c, 3e0d
     - 16 bytes random; bit 6 of byte 3 is the flag
   * - ``3c16``
     - BLUETOOTH_LE_MODE_STATUS
     - 3e0c, 3e0d
     - ``u8``
   * - ``3c17`` / ``3c18`` / ``3c19``
     - LE_AD_PACKET_IDENTIFIER (/ LEFT / RIGHT)
     - 3e0c / 3e0d
     - ``start u8 | end u8 | bytes[end-start+1]``
   * - ``3c1a``
     - TARGET_ANNOUNCEMENT_LE_AD
     - 3e0c, 3e0d
     - ``u8``: ``0x01`` REQUEST
   * - ``3c1b``
     - COMPLETE_BLUETOOTH_FRIENDLY_NAME
     - 3e26
     - ``total_len u8 | chunk_len u8 | UTF-8 chunk`` (≤ 20 bytes total)
   * - ``3c1c``
     - SYNC_BLUETOOTH_FRIENDLY_NAME_INDEX
     - 3e26
     - ``index u8`` (offset of next chunk)
   * - ``3c1d``
     - BLUETOOTH_PUBLIC_ADDRESS
     - 3e28
     - ASCII ``XX:XX:XX:XX:XX:XX`` (17 bytes)
   * - ``3c1e``
     - TRIGGER_LE_PAIRING
     - 3e29
     - write ``01``
   * - ``3c20``–``3c24``
     - MASTER_CAPABILITY, GROUP_CONTROL, GROUP_STATUS, ROLE_OF_DEVICE, NUMBER_OF_PLAYER
     - 3e02 (+3e03, 3e09)
     - speaker grouping
   * - ``3c30``–``3c32``
     - MASTER_BROADCAST_CAPABILITY, GROUP_CONTROL_BROADCAST, GROUP_STATUS_BROADCAST
     - 3e03, 3e09
     - speaker broadcast
   * - ``3c40``
     - NW_SETTING_STATUS
     - 3e04
     -
   * - ``3c50``
     - MODEL_FEATURES
     - 3e07
     -
   * - ``3c60``
     - **TANDEM_HPC_TO_ACC**
     - 3e20
     - raw MDR frame bytes (phone → headphones)
   * - ``3c61``
     - **TANDEM_HPC_FROM_ACC**
     - 3e20
     - raw MDR frame bytes (headphones → phone, notify)
   * - ``3c62`` / ``3c63``
     - TANDEM_MC_TO_ACC / FROM_ACC
     - 3e21, 3e23
     -
   * - ``3c64`` / ``3c65``
     - TANDEM_FIESTABLE_TO_ACC / FROM_ACC
     - 3e24
     -
   * - ``3c66`` / ``3c67``
     - TANDEM_SSH_TO_ACC / FROM_ACC
     - 3e25
     -
   * - ``3c68``
     - LE_AUDIO_SWITCH_SUPPORTED_COMPATIBILITY
     - 3e27
     - ``version u8``
   * - ``3c80``–``3c85``
     - BLANC_FOTA_DATA_SINK, READY_TRANSFER, DATA_SIZE, SSS_FOTA_DATA_SINK, SSS_FOTA_REQUEST,
       SSS_FOTA_NOTIFICATION
     - 3e30
     - DATA_SIZE ``u8``: ``00`` 4 KiB, ``01`` 40 KiB, ``02`` 400 KiB, ``03`` 1 MiB, ``04`` 2 MiB
   * - ``3c90``
     - READY_TO_START_INITIAL_COMMUNICATION
     - 3e23, 3e24
     - ``u8``: ``00`` NOT_READY, ``01`` READY_TO_CONNECT
   * - ``3c91``
     - **WRITABLE_VALUE_LENGTH**
     - 3e20, 3e21, 3e23, 3e24, 3e25
     - ``len u16 BE``
   * - ``3c92``
     - BEACON_INFO
     - Tandem services
     - ``u16 BE | u16 BE`` (default ``FFFF FFFF``)
   * - ``3c93``
     - **DETERMINE_MTU**
     - Tandem services
     - ``u8``: ``00`` ERROR, ``01`` MTU_IS_DETERMINED
   * - ``3c94``
     - OPTIMAL_MTU
     - 3e25
     - ``mtu u16 BE``, valid 23–512
   * - ``3ca0``–``3cdc``
     - SSH\_* (interface/service/firmware version, OOB, Seeds signing, device ID, pairing check,
       RSA public key, HDMI/ARC, ACS, TV power/product code/launch) and IP_INFORMATION,
       NOTIFICATION_TRIGGER, SSH_CONNECTION_STATUS
     - 3e0b, 3e0e, 3e0f, 3e10
     - home theatre setup; not used by Sound Connect

.. _ble-and-other-transports-ble-tandem-mdr-over-gatt:

BLE Tandem (MDR over GATT)
--------------------------

The same MDR frames as on RFCOMM (:doc:`transport.md <transport>`) carried over two
characteristics. Only the headphone service is wired up: the session always uses
TANDEM_V2_HPC_SERVICE with TANDEM_HPC_FROM_ACC and TANDEM_HPC_TO_ACC, and command table set
TABLE_SET_2 (v2 tables).

.. list-table::
   :header-rows: 1

   * - Role
     - Characteristic
     - Property used
   * - phone → device
     - ``5b833c60-6bc7-4802-8e9a-723ceca4bd8f`` TANDEM_HPC_TO_ACC
     - Write Without Response (``WRITE_TYPE_NO_RESPONSE`` = 1)
   * - device → phone
     - ``5b833c61-6bc7-4802-8e9a-723ceca4bd8f`` TANDEM_HPC_FROM_ACC
     - Notify (CCCD ``00002902-…``)
   * - setup
     - ``5b833c91-…`` WRITABLE_VALUE_LENGTH
     - Read
   * - setup (optional)
     - ``5b833c93-…`` DETERMINE_MTU
     - Notify

Service: ``5b833e20-6bc7-4802-8e9a-723ceca4bd8f``. If it is missing after discovery the attempt
fails.

.. _ble-and-other-transports-framing:

Framing
~~~~~~~

None beyond MDR. Outgoing frames are built by the normal writer
(``3E | type | seq | len | payload | sum | 3C``, escaped) and split into pieces of at most
*writable value length* bytes (plain slicing, no per-piece header); ACK frames (9 bytes) are
written whole. Each notification is appended to the stream parser unchanged, so the receiver
reassembles by scanning for ``3E … 3C`` exactly as on RFCOMM. Retransmit timing: 750 ms × 10 tries,
``LARGE_DATA_MDR`` 5000 ms × 2.

Write queue:

.. list-table::
   :header-rows: 1

   * - Step
     - Behaviour
   * - Enqueue
     - each fragment is handed to a single-thread executor; the runnable adds it to a concurrent
       queue
   * - Gate
     - while the previous write's semaphore has 0 permits, the runnable busy-loops (no timeout)
       until the write-without-response callback (status 0) releases it
   * - Write
     - poll the queue, create a new semaphore with one permit, then write the fragment without
       response. The bytes written are the runnable's own fragment, not the polled element; with
       one executor thread the queue never holds more than that fragment, so they are the same
   * - Wait
     - acquire the fresh semaphore with a 500 ms timeout. It starts with 1 permit, so it returns at
       once; the effective pacing is the busy-loop above, i.e. one write in flight until the
       stack's write callback
   * - GATT lock
     - the write also takes the connection-wide GATT semaphore (≤ 5 s, released in the write
       callback); on timeout the write returns false
   * - Failure
     - a false write fails ("Fail to write characteristic !"), closes the GATT link, and reports
       the session closed

.. _ble-and-other-transports-mtu:

MTU
~~~

.. list-table::
   :header-rows: 1

   * - Step
     - Value
   * - ATT MTU request after connect (made when the connector is built to request the MTU, as Sound
       Connect does)
     - request MTU 517 50 ms after connect, then service discovery
   * - Read WRITABLE_VALUE_LENGTH
     - ``u16 BE`` = max bytes per write; app warns if ``len + 3`` < 20 or > 512 but uses it anyway
   * - Default before the read
     - 17
   * - Fragment size used by the writer
     - WRITABLE_VALUE_LENGTH

``OPTIMAL_MTU`` (``3c94``, u16 BE, 23–512) is listed only for the SSH service ``3e25`` and is not
read by the headphone path even though ``*_READ_OPTIMAL_MTU`` / ``*_CHANGE_MTU`` result values
exist. DETERMINE_MTU is only read when the connector was built without requesting the MTU; the one
headphone connector always requests it, so Sound Connect never uses DETERMINE_MTU. Whether
headphone firmware implements it is under
:ref:`Hardware verification <ble-and-other-transports-hardware-verification>`.

.. _ble-and-other-transports-session-setup-xl0av-callable-xl0ad:

Session setup
~~~~~~~~~~~~~

1. LE GATT connect (autoConnect=false, TRANSPORT_LE=2), sleep 1 s, optional cache refresh, request
   MTU 517, discover services.

2. Discovery check: at least one Sony service, no unlisted/misplaced characteristics in non-``opt``
   services.

3. **Only if the ATT MTU was not requested by the app**: enable notify on DETERMINE_MTU, wait ≤ 10
   s for a notification with value ``01`` (MTU_IS_DETERMINED), disable the notification, wait ≤ 5 s.
   On the Sound Connect headphone path this step is skipped.

4. Read WRITABLE_VALUE_LENGTH, wait ≤ 2 s.

5. Enable notify on TANDEM_HPC_FROM_ACC (CCCD write), wait ≤ 5 s.

6. ``SUCCESS`` → the MDR session starts (v2 tables); the normal MDR handshake
   (``CONNECT_GET_PROTOCOL_INFO``, …) follows over this link.

Result values: SUCCESS, FAIL_UNKNOWN,
{FAIL,TIMEOUT,INTERRUPT}_READ_OPTIMAL_MTU, {FAIL,TIMEOUT,INTERRUPT}_CHANGE_MTU,
FAIL_ENABLE_DETERMINE_MTU_NOTIFICATION,
{FAIL,TIMEOUT,INTERRUPT}_DISABLE_DETERMINE_MTU_NOTIFICATION, {TIMEOUT,INTERRUPT}_DETERMINE_MTU,
{FAIL,TIMEOUT,INTERRUPT}_READ_WRITABLE_VALUE_LENGTH,
{FAIL,TIMEOUT,INTERRUPT}_ENABLE_TANDEM_FROM_ACC_NOTIFICATION.

.. _ble-and-other-transports-session-close-xl0at-callable-xl0ae:

Session close
~~~~~~~~~~~~~

If FROM_ACC notifications are on: write CCCD to disable, wait ≤ 5 s, then close the GATT
connection. Result values: SUCCESS, FAIL_UNKNOWN,
{FAIL,TIMEOUT,INTERRUPT}_DISABLE_TANDEM_FROM_ACC_NOTIFICATION. There is no MDR-level "goodbye".

.. _ble-and-other-transports-tandem-target-and-holding-device:

Tandem target and holding device
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The app keeps a *tandem target* (the GATT link carrying MDR) and an optional *holding device* (a
second GATT link to another address). When the target closes and a holding device is connected, the
session switches to it and reconnects MDR. A device type (``SINGLE``, ``TWS_LEFT``, ``TWS_RIGHT``)
is queued with each address, but the only caller passes ``SINGLE``, so Sound Connect never opens a
holding device.

.. _ble-and-other-transports-when-the-app-uses-gatt-instead-of-rfcomm:

When the app uses GATT instead of RFCOMM
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The connection mode is ``SPP`` or ``GATT``. Three routes lead to GATT:

1. **Paired as LE Audio.** The app picks ``GATT`` when the stored device's pairing service is
   ``LEA`` and LE Audio is connected (for a true-wireless pair it picks one earbud's address). If LE
   Audio is not connected and a classic address is known, it logs "LEA device but LE Audio not
   connected. Falling back to SPP via Classic BD address." and uses RFCOMM. Classic-paired devices
   always use ``SPP``.

2. **Fallback inside the SPP route**, only when **both** hold:

.. list-table::
   :header-rows: 1

   * - Condition
     - Check
   * - Phone is a Sony Xperia with Qualcomm LE Audio
     - system property ``vendor.somc.qti_lea.support`` == ``true`` (read via reflection)
   * - Headphones advertise the marker UUID
     - Android's cached service-UUID list contains ``443cce33-e85d-4b85-8d53-6e319ede53ae``

The app holds ``443cce33-…`` in only one place and with no name; its whole meaning to the app is
"take the GATT route on Xperia QTI phones". What record carries it on the device is under
:ref:`Hardware verification <ble-and-other-transports-hardware-verification>`.

3. **Card tap on a scanned BLE device**: when the advertisement signals that MDR over GATT is
   reachable and one of the card-tap bits is set (bits in
   :ref:`Sony advertisements <ble-and-other-transports-sony-advertisements>`), the app connects
   ``GATT`` directly; otherwise the classic registration flow runs.

In all cases the GATT connect sequence above runs. The app separately classifies a bonded device as
``LE_AUDIO`` when its UUIDs contain ``0000184e-…`` (Audio Stream Control Service) but not
``0000110b-…`` (A2DP Audio Sink), otherwise ``A2DP``.

.. _ble-and-other-transports-le-audio-specifics:

LE Audio specifics
------------------

.. list-table::
   :header-rows: 1

   * - Item
     - Detail
   * - Transport for control
     - MDR over GATT when paired as LEA with LE Audio connected, or on Xperia+QTI LEA phones
       (above); otherwise RFCOMM
   * - LE Audio settings
     - carried in MDR v2 ``LEA`` groups (table 1 base ``0x40``, table 2 base ``0x60``), e.g.
       connection mode HIGH_RELIABILITY / LOW_LATENCY / LOW_LATENCY_WITH_EQ_RESTRICTION (see
       ``reference/commands.json``)
   * - Pre-pairing compatibility check
     - GATT read of ``LE_AUDIO_SWITCH_SUPPORTED_COMPATIBILITY`` (``5b833c68``, ``u8`` version) in
       service ``5b833e27``; if the version is supported (table below) show the LEA pairing guide,
       otherwise ask the user to factory-reset the headphones. For connected devices the same
       version comes from the stored MDR table-2 reply ``LEA_RET_CAPABILITY`` ``61 01 version``
   * - Coordinated set (L/R earbuds)
     - app reads the earbuds' LE Left / LE Right addresses from an MDR table-1 capability and
       treats a new device as part of the set if its address matches
   * - Classic/LE switch
     - MDR commands, not GATT
   * - Device type
     - ``SINGLE``, ``TWS_LEFT``, ``TWS_RIGHT``; only ``SINGLE`` is used

**Accepted compatibility versions** (the list is a JSON string compiled into the app, so it does
not depend on runtime data):

.. list-table::
   :header-rows: 1

   * - Version
     - ``limitation``
     - Accepted when
   * - ``0``
     - (special case)
     - always
   * - ``1``
     - ``whiteList``
     - phone ``Build.MANUFACTURER`` = ``Sony`` **and** ``Build.SOC_MODEL`` = ``SM8550``; on Android
       < 13 both are ``""``, so never
   * - ``2``
     - ``nothing``
     - always
   * - ``3``
     - ``nothing``
     - always
   * - other
     - —
     - never

Overrides: the check is skipped (returns true) on Xperia QTI LEA phones, and it returns true when
the connected device lists ``TWS_SUPPORTS_LEA_UNI_LEA_BROAD``. A ``blackList`` limitation is also
implemented (accept unless the phone is listed) but no list entry uses it.

.. _ble-and-other-transports-sony-gatt-pairing-services:

Sony GATT pairing services
--------------------------

BLE-assisted pairing of the classic link, run as a sequence of steps over an LE connection found
by scanning Sony advertisements.

.. list-table::
   :header-rows: 1

   * - Service
     - Steps
   * - BLUETOOTH_PAIRING_SERVICE ``5b833e05``
     - notify on BLUETOOTH_MODE_STATUS → read BLUETOOTH_FRIENDLY_NAME → write BLUETOOTH_MODE =
       ``01`` (INQUIRY_SCAN) → notification ``00`` SUCCESS → Companion Device Manager association
       by name
   * - BLUETOOTH_PAIRING_COMPLETE_NAME_SERVICE ``5b833e26``
     - as above, but the name is fetched in chunks: notify on COMPLETE_BLUETOOTH_FRIENDLY_NAME,
       each notification ``total u8 | chunk_len u8 | chunk``; app writes
       SYNC_BLUETOOTH_FRIENDLY_NAME_INDEX = bytes received so far until ``total`` reached
   * - BLUETOOTH_CTKD_PAIRING ``5b833e28``
     - notify on BLUETOOTH_MODE_STATUS → write BLUETOOTH_MODE = ``01`` → on ``00`` read
       BLUETOOTH_PUBLIC_ADDRESS (ASCII MAC) → pair classic to that address
   * - LE_AUDIO_CAPABILITY_FOR_HPC ``5b833e27``
     - read LE_AUDIO_SWITCH_SUPPORTED_COMPATIBILITY

The LE-pairing characteristics of ``3e0c``/``3e0d`` (BLUETOOTH_LE_MODE, BLUETOOTH_LE_MODE_STATUS,
LE_AD_PACKET_IDENTIFIER*, TARGET_ANNOUNCEMENT_LE_AD) and BEACON_INFO are defined but not used.
Sound Connect never reads, writes or subscribes to them, so the byte layouts in the characteristics
table are everything the app defines. For BLUETOOTH_LE_MODE the app writes 16 random bytes with
bit 6 of byte 3 forced to its flag, and reads only that bit back. What firmware does
with them is under
:ref:`Hardware verification <ble-and-other-transports-hardware-verification>`.

.. _ble-and-other-transports-csr-gaia:

CSR GAIA
--------

Qualcomm/CSR's GAIA library is used **only** for firmware and voice-guidance update of CSR-chip
models. No headphone settings go over GAIA.

.. _ble-and-other-transports-which-devices:

Which devices
~~~~~~~~~~~~~

The device reports an update-method byte over MDR (also the voice-guidance ``UPDATE_METHOD`` in v1
table 2):

.. list-table::
   :header-rows: 1

   * - Byte
     - Method
     - Module
   * - ``0x00``
     - TANDEM_METHOD
     - MDR
   * - ``0x10``
     - CSR_METHOD
     - CSR → GAIA
   * - ``0x11``
     - CSR_RESUMABLE_METHOD
     - CSR
   * - ``0x12``
     - CSR_TWS_METHOD
     - CSR
   * - ``0x13``
     - CSR_TWS_RESUMABLE_METHOD
     - CSR
   * - ``0x20`` / ``0x21`` / ``0x23`` / ``0x25`` / ``0x27``
     - MTK_METHOD / MTK_RESUMABLE / MTK_TWS_RESUMABLE / MTK_BACKGROUND_RESUMABLE /
       MTK_TWS_BACKGROUND_RESUMABLE
     - MTK → Airoha

Flags: ``0x01`` resumable, ``0x02`` TWS, ``0x04`` background transfer; high nibble = module.
Equivalent names: CSR, MTK_RHO_W_DISCONNECTION, MTK_TRANSFER_WO_DISCONNECTION, TANDEM, USING_MC_APP,
NOT_SUPPORTED.

.. _ble-and-other-transports-link:

Link
~~~~

GAIA connects over RFCOMM to ``7B265B0E-2232-4D45-BEF4-BB8AE62F813D`` using transport ``BT_GAIA``.
``BT_SPP`` would use ``00001101-0000-1000-8000-00805F9B34FB`` (SPP); the app always passes
``BT_GAIA``. A separate RFCOMM channel from MDR.

.. _ble-and-other-transports-packet-gaiae-parser-gaialinkcb-comcsrgaialibrarya:

Packet
~~~~~~

::

   0xFF | version 0x01 | flags | payload_len (u8) | vendor_id (u16 BE) | command_id (u16 BE) | payload | [checksum]

.. list-table::
   :header-rows: 1

   * - Field
     - Size
     - Value
   * - SOF
     - 1
     - ``FF``
   * - version
     - 1
     - ``01``
   * - flags
     - 1
     - bit 0 = checksum present (app sends ``00``)
   * - payload length
     - 1
     - 0–254 (error above 254)
   * - vendor ID
     - 2
     - ``000A`` CSR, ``012D`` Sony
   * - command ID
     - 2
     - bit 15 (``0x8000``) = acknowledgement; ID = ``cmd & 0x7FFF``
   * - payload
     - n
     - ACK payload byte 0 = status
   * - checksum
     - 0/1
     - XOR of all preceding bytes, when flags bit 0

Status values: ``00`` SUCCESS, ``01`` NOT_SUPPORTED, ``02`` NOT_AUTHENTICATED, ``03``
INSUFFICIENT_RESOURCES, ``04`` AUTHENTICATING, ``05`` INVALID_PARAMETER, ``06`` INCORRECT_STATE,
``07`` IN_PROGRESS. Event ``0x4003`` payload byte 0 = event ID ordinal: ``00`` START,
``01`` RSSI_LOW_THRESHOLD, ``02`` RSSI_HIGH_THRESHOLD, ``03`` BATTERY_LOW_THRESHOLD, ``04``
BATTERY_HIGH_THRESHOLD, ``05`` DEVICE_STATE_CHANGED, ``06`` PIO_CHANGED, ``07`` DEBUG_MESSAGE,
``08`` BATTERY_CHARGED, ``09`` CHARGER_CONNECTION, ``0A`` CAPSENSE_UPDATE, ``0B`` USER_ACTION,
``0C`` SPEECH_RECOGNITION, ``0D`` AV_COMMAND, ``0E`` REMOTE_BATTERY_LEVEL, ``0F`` KEY, ``10``
DFU_STATE, ``11`` UART_RECEIVED_DATA, ``12`` VMU_PACKET. An ``EVENT START`` before the link is
marked up counts as "connected".

.. _ble-and-other-transports-commands-the-app-sends:

Commands the app sends
~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Vendor
     - Command
     - Name (standard CSR name; Sony log string where given)
     - Payload
   * - ``000A``
     - ``0304``
     - GET_APPLICATION_VERSION
     - — (ACK payload read as u16 at offset 7 = version)
   * - ``000A``
     - ``0640``
     - VM_UPGRADE_CONNECT ("GAIA_COMMAND_VM_UPGRADE_CONNECT", sent 300 ms after connect)
     - —
   * - ``000A``
     - ``0641``
     - VM_UPGRADE_DISCONNECT
     - —
   * - ``000A``
     - ``0642``
     - VM_UPGRADE_CONTROL
     - VMU packet (below)
   * - ``000A``
     - ``4001``
     - REGISTER_NOTIFICATION
     - ``12`` (VMU_PACKET)
   * - ``000A``
     - ``4002``
     - CANCEL_NOTIFICATION
     - ``12``
   * - ``000A``
     - ``4003``
     - EVENT_NOTIFICATION (device → app)
     - ``12 | VMU packet``
   * - ``012D``
     - ``0200``
     - Sony passthrough / DFU control
     - ``op u8``

Sony vendor command ``012D/0200`` sub-opcodes; the device answers with an unsolicited ``012D/0200``
packet ``op|0x80 | status u8`` (``00`` = OK):

.. list-table::
   :header-rows: 1

   * - op
     - Response
     - Name (log string)
     - Purpose
   * - ``00``
     - ``80``
     - BEGIN_PASSTHROUGH_REQ
     - TWS models: sent before the VM-upgrade transfer
   * - ``01``
     - ``81``
     - END_PASSTHROUGH_REQ
     - sent after the transfer, and before the version checks of the WF-1000X 2.0.0 flow
   * - ``02``
     - ``82``
     - GAIA_SONY_DFU_ENTER_REQ
     - enter DFU; only in the WF-1000X 2.0.0 flow
   * - ``03``
     - the next GAIA packet, whatever its command
     - (no log string)
     - right-channel application version: payload ≥ 9 bytes, ``u16 BE`` at payload offset 7,
       formatted ``%3x`` and compared with the new version minus dots; ``ffff`` = Rch not
       connected, other mismatch = version error. Sent only in the WF-1000X 2.0.0 Lch-first flow,
       after ``000A/0304`` returned the Lch version in the same encoding

.. _ble-and-other-transports-vm-upgrade-packets-p9b:

VM upgrade packets
~~~~~~~~~~~~~~~~~~

::

   opcode (u8) | length (u16 BE) | data

.. list-table::
   :header-rows: 1

   * - Opcode
     - Name (standard CSR VM upgrade)
     - Direction
     - Data as used by the app
   * - ``01``
     - UPGRADE_START_REQ
     - →
     - —
   * - ``02``
     - UPGRADE_START_CFM
     - ←
     -
   * - ``03``
     - UPGRADE_DATA_BYTES_REQ
     - ←
     - ``bytes u32 BE | offset u32 BE``
   * - ``04``
     - UPGRADE_DATA
     - →
     - ``last u8 (01 on final) | ≤ 250 bytes``
   * - ``07``
     - UPGRADE_ABORT_REQ
     - →
     - —
   * - ``08``
     - UPGRADE_ABORT_CFM
     - ←
     - restart sync
   * - ``0C``
     - UPGRADE_TRANSFER_COMPLETE_RES
     - →
     - ``00``
   * - ``0E``
     - UPGRADE_IN_PROGRESS_RES
     - →
     - ``00``
   * - ``0F``
     - UPGRADE_COMMIT_REQ
     - ←
     - answered with ``10``
   * - ``10``
     - UPGRADE_COMMIT_CFM
     - →
     - ``00``
   * - ``11``
     - UPGRADE_ERROR_WARN_IND
     - ←
     -
   * - ``12``
     - UPGRADE_COMPLETE_IND
     - ←
     - update done
   * - ``13``
     - UPGRADE_SYNC_REQ
     - →
     - file identifier from the update file
   * - ``14``
     - UPGRADE_SYNC_CFM
     - ←
     - resume point (DATA_TRANSFER, VALIDATION, TRANSFER_COMPLETE, IN_PROGRESS, COMMIT)
   * - ``15``
     - UPGRADE_START_DATA_REQ
     - →
     - —
   * - ``16``
     - UPGRADE_IS_VALIDATION_DONE_REQ
     - →
     - —

Opcode names are the standard CSR VM-upgrade names; the APK has only numbers plus the log strings
``UPDATE_SYNC_CFM``, ``UPDATE_ERROR_WARN_IND``, ``UPDATE_ABORT_CFM``. Sequence: connect
GAIA → GET_APPLICATION_VERSION → (TWS: BEGIN_PASSTHROUGH / Lch-first transfer) →
REGISTER_NOTIFICATION(VMU_PACKET) → VM_UPGRADE_CONNECT → SYNC_REQ →
START_REQ → START_DATA_REQ → DATA_BYTES_REQ/DATA loop → IS_VALIDATION_DONE → TRANSFER_COMPLETE_RES
→ IN_PROGRESS_RES → COMMIT → COMPLETE_IND → CANCEL_NOTIFICATION → VM_UPGRADE_DISCONNECT.

.. _ble-and-other-transports-other-mdr-data-types:

Other MDR data types
--------------------

Data-type byte = kind (high nibble) | table number (low nibble) (the table number is masked with
``0x0F``):

.. list-table::
   :header-rows: 1

   * - Low nibble
     - Name
     - DATA (``0x0_``, ACK)
     - SHOT (``0x1_``, no ACK)
     - LARGE_DATA (``0x2_``, ACK)
     - Product family
   * - ``0``
     - TANDEM_NO1
     - ``00`` DATA
     - ``10`` SHOT
     -
     - original Tandem
   * - ``1``
     - ACK
     - ``01`` ACK
     -
     -
     -
   * - ``2``
     - MC_NO1
     - ``02`` DATA_MC_NO1
     - ``12`` SHOT_MC_NO1
     -
     - Music Center (audio systems)
   * - ``7``
     - SSH
     - ``07`` DATA_SSH
     -
     - ``27`` LARGE_DATA_SSH
     - home theatre ("SSH")
   * - ``8``
     - DJ
     - —
     -
     -
     - DJ / party speakers
   * - ``9``
     - ICD
     - ``09`` DATA_ICD
     - ``19`` SHOT_ICD
     -
     - IC recorders
   * - ``A``
     - EV
     - ``0A`` DATA_EV
     - ``1A`` SHOT_EV
     -
     - none named
   * - ``B``
     - LED_BULB
     - —
     -
     -
     - LED bulb speaker
   * - ``C``
     - MDR_NO1
     - ``0C`` DATA_MDR
     - ``1C`` SHOT_MDR
     - ``2C`` LARGE_DATA_MDR
     - headphones, table 1
   * - ``D``
     - COMMON
     - ``0D`` DATA_COMMON
     - ``1D`` SHOT_COMMON
     - ``2D`` LARGE_DATA_COMMON
     - shared across families
   * - ``E``
     - MDR_NO2
     - ``0E`` DATA_MDR_NO2
     - ``1E`` SHOT_MDR_NO2
     -
     - headphones, table 2
   * - ``F``
     - PRODUCT_INTERNAL
     -
     -
     -
     - fallback for unlisted nibbles

Values match BSON data types (``BSON.NUMBER_INT`` = ``0x10``, ``NUMBER_LONG`` = ``0x12``, ``REGEX``
= ``0x0B``, ``REF`` = ``0x0C``, ``CODE`` = ``0x0D``, ``SYMBOL`` = ``0x0E``).

**No command tables exist for the non-MDR types.** Command enums exist only for MDR v1/v2 tables 1
and 2; only TABLE1 and TABLE2 are implemented. The app handles only ACK, DATA_MDR / SHOT_MDR
/ LARGE_DATA_MDR (table 1) and DATA_MDR_NO2 / SHOT_MDR_NO2 (table 2); table set 1 lacks
LARGE_DATA_MDR. Every other type, including DATA, DATA_COMMON, SHOT_COMMON, LARGE_DATA_COMMON,
DATA_EV, DATA_ICD, SHOT, SHOT_EV, SHOT_ICD, is logged as "Unknown data type", flagged as a
violation, and ACKed if its type requires an ACK. DATA_MC_NO1, DATA_SSH, LARGE_DATA_SSH and
SHOT_MC_NO1 are not listed at all (same default branch). Nothing in the app sends them.

.. _ble-and-other-transports-sony-advertisements:

Sony advertisements
-------------------

The scanner takes AD type ``0xFF`` whose company ID (little-endian) matches a known entry and passes
the bytes after the company ID; v2 fragments spread over several AD structures are joined, then
dispatched.

.. list-table::
   :header-rows: 1

   * - Name
     - Company ID (on air)
     - Payload prefix
   * - SONY_AUDIO
     - ``2D 01`` (0x012D Sony)
     - ``04 00 | version``
   * - SONY_LIGHTING
     - ``2D 01``
     - ``0A 00``
   * - IBEACON_SONY
     - ``4C 00`` (Apple)
     - ``02 15`` + UUID ``00000000-7A46-1001-B000-001C4D2CA2D7``

**SONY_AUDIO v1** (offsets after the company ID):

.. list-table::
   :header-rows: 1

   * - Off
     - Size
     - Field
   * - 0
     - 2
     - ``04 00``
   * - 2
     - 1
     - version ``01``
   * - 3
     - 1
     - model ID
   * - 4
     - 1
     - model byte
   * - 5
     - 1
     - model color
   * - 6
     - 4
     - u32 BE; not used by Sound Connect
   * - 10
     - 2
     - capability bits ``u16 BE``, tested with masks ``0001``…``0400``; see below
   * - 12
     - 1
     - proximity TX power (signed): the RSSI threshold every sample must reach before BLE-assisted
       pairing proceeds
   * - 13
     - 1
     - group-status bits 7–5, flag bit 4, output-channel bits 3–1, flag bit 0
   * - 14
     - 4
     - u32; parsed, not retained
   * - 18
     - 1
     - u8; parsed, not retained
   * - 19
     - 1
     - Android: low nibble transmitting line (``0`` SPP, ``1`` GATT, ``3`` SPP_OR_GATT), high
       nibble audio stream type (``0x00`` A2DP, ``0x10`` LE_AUDIO, ``0x20`` A2DP_OR_LE_AUDIO)
   * - 20
     - 1
     - iOS: transmitting line (``0`` IAP, ``1`` GATT, ``3`` IAP_OR_GATT) + stream type
   * - 21
     - 1
     - Bluetooth spec bits (bits 0–2 only)
   * - 22
     - 1
     - device status (bit 0 only)

**SONY_AUDIO v2**: ``04 00 02 | chunk_count u8 | chunks``; chunk header byte = body length (high
nibble) | chunk type (low nibble); chunks must end exactly at the end of the data.

.. list-table::
   :header-rows: 1

   * - Name
     - Code
     - Body
     - Fields
   * - BASIC_INFORMATION
     - 0
     - 11
     - model ID, model, model color, proximity TX power (i8, as v1 offset 12), u32 (as v1 offset
       6), capability bytes ``cap0``, ``cap1``, ``cap2``
   * - TANDEM_TRANSMITTING_LINE_AUDIO_STREAM
     - 3
     - 3–4
     - Android line/stream, iOS line/stream, BT spec bits, [device status]
   * - DEVICE_STATUS_FOR_SSH
     - 4
     - 4
     - status bits, battery (7 bits, ``7F`` none), update-type/status nibbles, reset counter
   * - CLASSIC_BLUETOOTH_HASH_FOR_SSH
     - 5
     - 4 or 8
     - one or two u32 hashes
   * - TV_PRODUCT_INFORMATION
     - 6
     - 4
     - u32 ≤ 99 999 999
   * - DEVICE_STATUS_FOR_OPT_SPK
     - 7
     - 3
     - major, minor, link-status bits 1–0, role bits 4–2, flags ``0x40``/``0x80``

Model ID (by category): PAS ``00``–``03``, HAS ``10``–``14``, HA ``20``–``29`` (HA_OPT_SPK ``28``),
MDR ``30`` MDR_TEST, ``31`` WH, ``32`` WF, ``33`` WI, ``34`` WF_G, ``35`` WH_G, DMP ``40``–``41``,
TV ``50``–``51``. Decoded results are stored in the parsed advertisement structure.

**Capability bits.** The advertisement bits are copied into a structure whose original field names
are not preserved. Only ten fields have getters, and Sound Connect uses five of them on scanned
devices; those bits are named here by what the app does with them:

.. list-table::
   :header-rows: 1

   * - Bit
     - Meaning to the app
   * - v2 ``cap0`` bit 0
     - device supports the LE Audio / Classic switch: run the ``5b833e27`` compatibility check and
       LEA pairing guide
   * - v2 ``cap1`` bit 0; v1 mask ``0020``
     - with the GATT-reachable bit, one of the card-tap bits must be set for the card-tap GATT
       connect (route 3 above)
   * - v2 ``cap1`` bit 3; v1: none (always false)
     - MDR over GATT is reachable at the advertising LE address; the GATT routes connect to that
       address
   * - v2 ``cap1`` bit 5; v1: none (always false)
     - pairing dialog uses ``BLUETOOTH_PAIRING_COMPLETE_NAME_SERVICE`` instead of
       ``BLUETOOTH_PAIRING_SERVICE``
   * - v2 ``cap2`` bit 4; v1: none (always false)
     - pair with ``BLUETOOTH_CTKD_PAIRING`` (``5b833e28``)

The remaining v1 masks (``0001``–``0010``, ``0040``–``0400``) are parsed but never read, and the
remaining v2 bits are either not read or read but never acted on by Sound Connect on a scanned
device. Their firmware meaning is under
:ref:`Hardware verification <ble-and-other-transports-hardware-verification>`. The
transmitting-line nibble is how a scanned device says whether MDR is reachable over SPP, GATT or
both.

.. _ble-and-other-transports-sensor-and-autoplay-gatt-sound-ar-head-tracking:

Sensor and AutoPlay GATT (Sound AR, head tracking)
--------------------------------------------------

Separate from the ``5b83`` family; own client stack.

.. list-table::
   :header-rows: 1

   * - UUID
     - Role
   * - ``45C93E07-D90D-4B93-A9DB-91E5DD734E35``
     - Sensor service (IMU streaming for head tracking / Sound AR)
   * - ``45C93C15/16/17/18-D90D-4B93-A9DB-91E5DD734E35``
     - command / response / event / extended sensor event
   * - ``F76ACB00-7CAB-495F-BB1A-E664598FD77F``
     - AutoPlay service
   * - ``F76ACB01`` / ``02`` / ``03-…``
     - command / response / event characteristic
   * - ``76c13020-fe8f-416a-b4c3-ee59d3ef95dc``
     - bondable-mode service, shared by both clients
   * - ``76c13022-…``
     - status characteristic, read after service discovery
   * - ``76c13021-…``
     - command characteristic: "Send Set Bondable Mode Command", written once the status read is
       done: ``01`` + clientId (2 bytes, from the AutoPlay/sensor caller) + ``01`` +
       ``76c13020fe8f416ab4c3ee59d3ef95dc`` (the service UUID as 16 raw bytes); the write callback
       then starts the sensor/AutoPlay notification setup
   * - ``0000180A`` / ``00002A28``
     - Device Information / Software Revision String read

These devices are found by a second advertisement format, company ID 0x012D:

.. list-table::
   :header-rows: 1

   * - Off
     - Size
     - Field (manufacturer data, 17 bytes, prefix ``13 00``)
   * - 0
     - 2
     - ``13 00``
   * - 2
     - 1
     - type
   * - 3
     - 2
     - uniqueId
   * - 5
     - 1
     - sensor bitmap (ACC, GYRO, MAG, COMPASS, HR, ACTIVITY)
   * - 6
     - 1
     - feature bitmap (bit 0 WEAR)
   * - 7
     - 2
     - sensorServiceVersion
   * - 9
     - 2
     - autoplayServiceVersion
   * - 11
     - 1
     - sensor connectable (``00`` CONNECTABLE, ``01`` calibration not done, ``FD`` Sound AR off,
       ``FE`` unsupported side)
   * - 12
     - 1
     - autoplay connectable (same values)
   * - 13
     - 2
     - connectedDeviceName1
   * - 15
     - 2
     - connectedDeviceName2

Service data for 16-bit UUID ``0xFD2A``, 14 bytes:

::

   type (1) | modelId (1) | modelNumber (1) | uniqueId (2) | componentInformation (1) | supportedSensorInformation (2) | sensorServiceVersion (2) | autoplayServiceVersion (2) | sensor connectable (1) | autoplay connectable (1)

``0xFD2A`` is a Bluetooth SIG member UUID assigned to **Sony
Corporation**
(`SIG member_uuids.yaml <https://bitbucket.org/bluetooth-SIG/public/raw/main/assigned_numbers/uuids/member_uuids.yaml>`__).
Settings for these features (``HEAD_TRACKER``, ``SOUND_AR``, ``SAR_OPTIMIZATION``,
``SAR_AUTO_PLAY_*``) go over MDR; LE Audio connections block them.

.. _ble-and-other-transports-everything-else:

Everything else
---------------

.. list-table::
   :header-rows: 1

   * - Item
     - Over Bluetooth
     - What it is
   * - UUIDs ``96CC203E-5068-46AD-B32D-E316F5E069BA`` / ``956C7B26-D49A-4BA8-B03F-B17D393CB6E2``
     - RFCOMM
     - MDR SPP UUIDs for table set 1 / table set 2; ``BA69E0F5-16E3-2DB3-AD46-68503E20CC96`` and
       ``E2B63C39-7DB1-3FB0-A84B-9AD4267B6C95`` are the same UUIDs byte-reversed, matched as a
       workaround for Android returning reversed SDP UUIDs
   * - ``443cce33-e85d-4b85-8d53-6e319ede53ae``
     - service-UUID marker
     - "MDR over GATT available" marker; its only use (see above)
   * - Companion Device Manager
     - association
     - filter on the MDR SPP UUID ``96CC203E-…``
   * - LE Audio profile proxy
     - yes
     - requests profile proxy 22 (AOSP ``LE_AUDIO``), group ID, connected devices. On Xperia QTI
       phones with API ≥ 33 it asks for profile **32** instead, which is ``GROUP_CLIENT`` ("Group
       Operation Profile (Client Role)") in Qualcomm's CAF/CLO Bluetooth framework
       (`CAF BluetoothProfile <https://github.com/FortuneOS-CAF/platform_packages_modules_Bluetooth/blob/vic/framework/java/android/bluetooth/BluetoothProfile.java>`__;
       AOSP stops at 31,
       `AOSP BluetoothProfile <https://android.googlesource.com/platform/packages/modules/Bluetooth/+/refs/heads/main/framework/java/android/bluetooth/BluetoothProfile.java>`__).
       The app only stores that proxy to mark the profile service as observed; connected devices on
       those phones come from A2DP ("Qualcomm PF case")
   * - A2DP profile proxy
     - yes
     - connection state only
   * - LE Audio support check
     - —
     - Android LE Audio support query (API 33+)
   * - Auracast / broadcast
     - via MDR
     - headset scans/receives itself; app sends Auracast scanning/reception/password commands in
       MDR table 2 ``PARTY``/``LEA``. No broadcast-assistant, BASS, broadcast code or PA sync in
       the app
   * - Voice assistants (Alexa, Google, Tencent Xiaowei, Sony)
     - via MDR
     - selected with an MDR voice-assistant value (``30`` voice recognition, ``31`` Google, ``32``
       Alexa, ``33`` Xiaowei, ``34`` Sony); Alexa setup hands off to ``com.amazon.dee.app``. No
       AMA/GAA transport in the app
   * - Spotify / QQ Music / Amazon Music
     - via MDR
     - Quick Access app launch (``spotify://`` …)
   * - Party Connect, Fiestable
     - GATT (speakers) / MDR (headsets)
     - ``5b833e09`` / ``5b833e24`` services exist in the library; headsets use MDR table 2
       ``PARTY``
   * - Google Fast Pair, Microsoft Swift Pair
     - **absent**
     - no ``FE2C``, no ``gms.nearby``, no Swift Pair beacon
   * - HFP vendor AT (``+XAPL``, ``+IPHONEACCEV``, ``VENDOR_SPECIFIC_HEADSET_EVENT``), HID, AVRCP,
       CSIP, HAP, VCP APIs
     - **absent**
     - —
   * - concierge
     - no
     - cloud help; ``08cd1c37-3f86-3263-a94b-d5c1e28cc343`` is an app/service ID passed to it
   * - automagic
     - no
     - HTTPS downloader
   * - earcapture
     - no
     - ear photo upload for 360 Reality Audio
   * - ishinlib, contextlib
     - no
     - on-phone activity/place recognition
   * - ``f64231d3-4215-4bb8-9357-b251c11e863c``
     - no
     - token required by AutoPlay's data reset

.. _ble-and-other-transports-airoha-race:

Airoha RACE
-----------

Airoha's (MediaTek) RACE protocol, from the bundled Airoha SDK (version ``1.5.8.2026090712``).
Sound Connect uses it **only** to write update
packages (firmware, voice-guidance, Sony voice-assistant) to Airoha/MTK-chip headphones. The Sony
integration adds UUIDs and chip dispatch but no Sony-specific RACE commands. The RACE IDs are not
named in this build; the names below are inferred from log strings.

.. _ble-and-other-transports-entry-from-the-app:

Entry from the app
~~~~~~~~~~~~~~~~~~

1. Init creates one update controller per update target (FW, VOICE_GUIDANCE,
   SONY_VOICE_ASSISTANT).

2. Transfer sets the device address (classic, or LE left/right) and the binary file, then starts
   with flags (low battery, background, TWS mode, resumable).

3. Install runs the commit process.

Routing: methods MTK_RHO_W_DISCONNECTION / MTK_TRANSFER_WO_DISCONNECTION (MDR update method
``0x2X``) come here; "RHO" (role hand-over) = MTK_RHO_W_DISCONNECTION.

**Entering/leaving update mode is done over MDR, not RACE** (around transfer and install):

.. list-table::
   :header-rows: 1

   * - Target
     - Enter
     - Leave
   * - Firmware (v2)
     - ``34 | method | 00`` (UPDT_SET_STATUS, ENABLE)
     - ``34 | method | 01``
   * - Firmware (v1, CSR and MTK)
     - ``34 01 00`` (UPDT_SET_STATUS, ENABLE); sent as table-1 DATA, not waited on for ``35 01 …``
     - ``34 01 01``
   * - Voice guidance (v2 table 2)
     - ``44 01 01 00`` (VOICE_GUIDANCE_SET_STATUS, inquired type ``01``
       MTK_TRANSFER_WO_DISCONNECTION_SUPPORT_LANGUAGE_SWITCH, status type ``01`` LANGUAGE, ENABLE)
     - ``44 01 01 01``

Where the switch sits relative to RACE (v1 or v2 MDR path, by table set):

.. list-table::
   :header-rows: 1

   * - Moment
     - MDR
   * - after download, before the first RACE packet (``1C00``/``1C14``)
     - enable; refusal → ``ABORT_TRANSFER_FAILED``, no RACE traffic
   * - transfer done, chain flag set
     - stays enabled; install runs at once. Every UI entry point sets the flag
   * - transfer done, flag clear
     - disable (state ``TRANSFERRED``)
   * - install start (before the commit process, i.e. ``1C02``/``1C11``) with the flag clear (a
       controller that did not run the transfer)
     - enable; refusal → install not started
   * - ``INSTALL_FAILED``, ``INSTALL_TIMEOUT``, any ``ABORT_*``, ``PAUSE``
     - disable
   * - controller disposed
     - disable
   * - ``INSTALLING``, ``TRANSFERRING``, ``DOWNLOADING``, ``INIT``
     - no change

The CSR controller does the same around GAIA.

UPDT method byte: ``10`` TANDEM, ``02`` MTK_TRANSFER_WO_DISCONNECTION, ``04`` …_AUTO_UPDATE, ``05``
MTK_TRANSFER_WITH_REPAIR_MODE, ``06`` MTK_TRANSFER_WITH_AC_CONNECTION_CHECK. See also
:doc:`voice-guidance.md <voice-guidance>`.

.. _ble-and-other-transports-carriers:

Carriers
~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Carrier
     - UUIDs
     - Details
   * - RFCOMM
     - ``8901DFA8-5C7E-4D8F-9F0C-C2B70683F5F0`` (``SONY_SPP_UUID``; replaces Airoha's default
       ``00000000-0000-0000-0099-AABBCCDDEEFF``)
     - separate RFCOMM channel from MDR; 2000-byte read buffer; write chunk 1100
   * - LE GATT
     - service ``DC405470-A351-4A59-97D8-2E2E3B207FBB``, TX (phone writes)
       ``BFD869FA-A3F2-4C2F-BCFF-3EB1EC80CEAD``, RX (notify, required)
       ``2A6B6575-FAF6-418C-923F-CCD63A56D955``
     - LE GATT connect (TRANSPORT_LE); CCCD notify on RX; chunk starts at 517 and drops to ATT MTU
       − 3 only if the stack reports a smaller MTU. The app never requests an MTU. Writes use the
       characteristic's default write type; only for MT2822/2833/2855 ("BLE FOTA is only supported
       on MT2822 and MT2833")

Unused Airoha defaults also present: BLE ``5052494D-2DAB-0341-6972-6F6861424C45`` with
characteristics ``43484152-2DAB-3141-…`` / ``43484152-2DAB-3241-…``, and ISSC UART
``49535343-FE7D/8841/1E4D-…``.

Each RACE packet is split into chunks of the carrier's size with no extra framing. The receive side
buffers bytes and dispatches on byte 0: ``05``/``15``/``07`` = RACE, ``04`` = HCI
event, ``02`` = ACL (``00 0F`` follows), anything else dropped; it rejects RACE totals > 2000 or <
6. Headers ``05``, ``15`` and ``07`` are parsed for length and queued identically;
the stages match replies on type and race_id only, so the header byte carries no meaning to the app
on receive.

.. _ble-and-other-transports-packet:

Packet
~~~~~~

::

   header (1) | type (1) | length (u16 LE) | race_id (u16 LE) | payload

.. list-table::
   :header-rows: 1

   * - Field
     - Size
     - Values
   * - header
     - 1
     - ``05``; ``05`` with bit ``0x10`` set = ``15``, but the flag is never set, so Sound Connect
       always sends ``05``. Third-party RACE tools use ``15`` for FOTA page writes
       (`race-toolkit WriteFlashPage <https://github.com/auracast-research/race-toolkit/blob/main/librace/packets.py>`__;
       ``RACE_HEAD_FOTA`` in
       `airreps-studio race.ts <https://github.com/airpodsreplicas/airreps-studio/blob/main/src/lib/race.ts>`__)
   * - type
     - 1
     - ``5A`` command, ``5B`` response, ``5D`` indication
   * - length
     - 2
     - LE; counts race_id + payload (total = length + 4)
   * - race_id
     - 2
     - LE
   * - payload
     - n
     - responses/indications: byte 6 = status (``00`` OK)

Many responses arrive as ``5D`` with the command's ID rather than ``5B``; each stage stores the
expected type. Example (InquiryFota, no payload): ``05 5A 02 00 00 1C``.

Relay to the other earbud (libfota1562/libcommon): ``5A`` id ``0D01``, payload =
``dest (2, e.g. FF 00 / FF 01) | complete inner RACE packet``; inner response at offset 8.
Device-initiated: ``5A 1C03`` cancel (``sender, recipient, reason``; app answers ``5B 1C03 00``
then ``5D 1C03 …``), ``5A 0900`` with module ``0x0014`` = RHO done.

.. _ble-and-other-transports-race-ids-used:

RACE IDs used
~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - ID
     - Name (log)
     - Payload / notes
   * - ``0402``
     - STORAGE_PAGE_PROGRAM
     - ``storageType | n | n × (crc8 | addr u32 LE | 256 data)``; all-``FF`` pages skipped
   * - ``0404``
     - Erase (flash partition)
     -
   * - ``0430``
     - Lock_Unlock
     -
   * - ``0431``
     - CompareExt / ComparePartition
     - ``storageType | role | addr u32 LE | len u32 LE`` → 32-byte SHA-256
   * - ``0432``
     - Erase (TWS)
     -
   * - ``0433``
     - GetEraseStatusExt
     - as ``0431``; 256 KiB blocks
   * - ``0900``
     - RHO done (device → app)
     -
   * - ``0A00``
     - Read NVKey (resp ``5B``)
     - ``key u16 LE | maxLen u16 LE (1000)``; keys ``1002`` chip name, ``F2B0`` device type,
       ``F2B5`` audio channel
   * - ``0A01``
     - WriteNV
     -
   * - ``0A03``
     - ReclaimNvkey
     -
   * - ``0CC4``
     - Get device role (resp ``5B``)
     -
   * - ``0CD4``
     - CheckAgentChannel
     -
   * - ``0CD6``
     - GetBattery / TwsGetBattery
     -
   * - ``0CD7``
     - RoleSwitch (RHO)
     - ≤ 3 tries, then RHO_FAIL
   * - ``0D00``
     - GetAvaDst (relay destinations)
     -
   * - ``0D01``
     - Relay passthrough
     - see above
   * - ``0E01`` / ``0E02``
     - SuspendDsp / ResumeDsp
     -
   * - ``1C00``
     - FOTA_PARTITION_INFO_QUERY / InquiryFota
     -
   * - ``1C01``
     - CheckIntegrity
     -
   * - ``1C02``
     - Commit
     - ``00``
   * - ``1C03``
     - Cancel / Stop
     - ``07 | 01 single / 03 dual | reason``
   * - ``1C04``
     - FOTA_QUERY_STATE
     -
   * - ``1C05``
     - DetachReset
     -
   * - ``1C06``
     - FOTA_WRITE_STATE
     - ``state u16 LE`` (``0200``, ``0201``, ``0210``, ``0211``)
   * - ``1C07``
     - GetVersion
     -
   * - ``1C08``
     - FotaStart
     - ``01 single / 03 dual | FotaModeId`` (LEA: mode ``| 0x10``)
   * - ``1C09``
     - GetFwInfo
     -
   * - ``1C0A``
     - FOTA_START_TRANSACTION
     -
   * - ``1C10``
     - TwsStartTransaction
     -
   * - ``1C11``
     - TwsCommit
     -
   * - ``1C12``
     - DUAL_DEVICES_QUERY_STATE
     -
   * - ``1C13``
     - TwsWriteState
     - ``state u16 LE`` × 2
   * - ``1C14``
     - TwsQueryPartition
     -
   * - ``1C19``
     - TwsActiveFota (old lib only)
     -
   * - ``1C1B``
     - FOTA_PING
     -
   * - ``1C1C``
     - QUERY_TRANSMIT_INTERVAL
     - ``01 | x``

.. _ble-and-other-transports-fota-sequence-libfota2833-g8d-libfota1568-x7d-has-the-same-structure:

FOTA sequence (libfota2833; libfota1568 has the same structure)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Single device: ``1C00`` → ``1C08`` → ``1C1C`` → ``0433`` → ``0431`` → ``1C0A`` → ``1C06 0200`` →
``0404`` → ``1C06 0201`` → ``1C06 0210`` → ``0402``… → ``1C01`` → ``1C06 0211`` → ``1C04``; install:
``1C02``.

TWS: ``1C14`` → ``1C08`` → ``1C1C`` → ``0433``/``0431`` → ``1C0A`` → ``1C06``+``1C13`` at ``0300``,
``0301``, ``0310`` → ``0432`` → ``0402``… → ``1C01`` (agent and partner) → ``1C13 0311`` →
``1C12``; install: ``1C11``; role switch ``0CD7``. Resume skips erase/compare.

libfota1562 queues ``0D00``, ``0A03``, ``0A01``, ``1C00``, ``1C07``, ``1C09``, ``0A00``, ``0CD6``,
``1C04``, each also as a ``0D01`` relay copy; commit sends ``0CD6``, ``1C01``, ``1C02`` direct and
relayed.

.. _ble-and-other-transports-chip-selection:

Chip selection
~~~~~~~~~~~~~~

The chip name is read from NVKey ``1002`` and matched by substring:

.. list-table::
   :header-rows: 1

   * - Chip name contains
     - ``CHIP_TYPE``
     - Library
   * - ``1562``
     - AB1562
     - libfota1562
   * - ``283``, ``158``, ``157``
     - MT2833
     - libfota2833
   * - ``285``
     - MT2855
     - on libfota2833
   * - ``2822``, ``1568``, ``1565``
     - MT2822
     - libfota1568
   * - other
     - MT2811
     - old Airoha library

.. _ble-and-other-transports-hardware-verification:

Hardware verification
---------------------

Each item depends only on headphone firmware; no app code, resource, native library or
hardware-tested open-source project determines it. GATT steps use any LE client (e.g.
``bluetoothctl`` ``gatt.*`` menu, nRF Connect); MDR frames follow :doc:`transport.md <transport>`.

.. list-table::
   :header-rows: 1

   * - #
     - What to verify
     - How
     - Outcome → meaning
   * - 1
     - TANDEM_HPC_TO_ACC write properties and WRITABLE_VALUE_LENGTH
     - On a device exposing ``5b833e20``: read the characteristic declaration of ``5b833c60`` and
       read ``5b833c91``
     - Properties include ``0x04`` (write without response) → Sound Connect's writes are accepted;
       only ``0x08`` → the device needs Write Request and Sound Connect's path fails. ``5b833c91``
       = ``u16 BE`` fragment size; ``len + 3`` outside 20–512 is what the app logs as a warning
   * - 2
     - DETERMINE_MTU / OPTIMAL_MTU on headphones
     - Connect over LE **without** an MTU exchange, enable notifications on ``5b833c93``, wait 10
       s; list the characteristics of ``5b833e20``
     - Notification ``01`` → MTU_IS_DETERMINED is implemented; ``00`` → ERROR; none → only the
       MTU-request (517) path works. ``5b833c94`` present in ``5b833e20`` → OPTIMAL_MTU served
       (the app ignores it either way)
   * - 3
     - Which record carries ``443cce33-…``
     - Classic SDP browse of the headphones (``sdptool records <addr>``) and LE GATT
       primary-service discovery
     - Found as an SDP service class in a record → note its service name (attribute ``0x0100``) and
       protocol list; found only as a GATT primary service → the cached service-UUID list learned
       it from LE discovery; absent on a device that Sound Connect drives over GATT on an Xperia
       QTI phone → contradicts the documented GATT route
   * - 4
     - Firmware use of the ``3e0c``/``3e0d`` LE-pairing characteristics and ``BEACON_INFO``
     - Discover ``5b833e0c``/``5b833e0d``; read ``3c15``, ``3c16``, ``3c17``–``3c19``, ``3c92``;
       write ``3c15`` with 16 bytes and bit 6 of byte 3 set, then clear
     - Service absent → headphones do not implement it. Present: a ``3c16`` notification
       ``00``/``01`` after the write → the bit requests/denies LE mode; ``3c17``–``3c19`` reads
       return ``start u8``, ``end u8``, then bytes: slices of the device's advertising packet
   * - 5
     - RACE header ``07`` and ``15`` from firmware
     - On RFCOMM ``8901DFA8-…`` send ``05 5A 02 00 00 1C`` and ``15 5A 02 00 00 1C`` (InquiryFota)
       and log byte 0 of every received frame during a FOTA
     - Replies keep the request's header → ``15`` is a request flag the device echoes; any ``07``
       frame → note its race_id/type; the app handles all three the same
   * - 6
     - SONY_AUDIO capability bits not read by Sound Connect
     - Capture the manufacturer data (``2D 01 04 00 …``) of several models and compare each unread
       bit with the model's ``CONNECT_RET_SUPPORT_FUNCTION`` list (frames in
       :ref:`models.md <models-hardware-verification>`)
     - A bit that tracks one support function across models names that function
   * - 7
     - Reply framing of Sony GAIA op ``03``
     - On a CSR TWS model (WF-1000X 2.0.0 flow) after ``END_PASSTHROUGH``: send
       ``FF 01 00 01 01 2D 02 00 03`` on RFCOMM ``7B265B0E-…``
     - Log the reply's vendor/command ID; payload ≥ 9 bytes with ``u16 BE`` at offset 7 = Rch
       application version, ``FFFF`` = Rch not connected (the app accepts any command ID)
