.. _models-models-and-protocol-families:

Models and protocol families
============================

Unverified against hardware; read from Sound Connect 13.4.0. Code references are the obfuscated
names in that build (paths under ``com/sony/songpal/`` shortened where unambiguous).

**Short version:** the app has no model-to-protocol table. It picks the protocol from the RFCOMM
service UUID the headphones advertise, then learns everything else (protocol version, model name,
supported functions) from the headphones at connect time. Per-model facts below come from the app's
code, from deductions over v2-only enums, or from captures by projects that talk to real
headphones; values none of these give are listed under
:ref:`Hardware verification <models-hardware-verification>`.

.. _models-protocol-families:

Protocol families
-----------------

.. list-table::
   :header-rows: 1

   * - Family
     - Link
     - Used for
     - Source
   * - Tandem MDR, **table set 1** (= protocol **v1**)
     - RFCOMM ``96CC203E-5068-46AD-B32D-E316F5E069BA``
     - Older headphones: all settings
     - ``wl0.i.f87555a``, ``zl0.c``, ``zl0.g``
   * - Tandem MDR, **table set 2** (= protocol **v2**)
     - RFCOMM ``956C7B26-D49A-4BA8-B03F-B17D393CB6E2``
     - Newer headphones: all settings
     - ``wl0.i.f87556b``, ``zl0.d``, ``zl0.f``
   * - BLE Tandem (GATT)
     - GATT service ``5b833e20-6bc7-4802-8e9a-723ceca4bd8f``
     - Same v2 messages over BLE, only on LE Audio Xperia phones (see below)
     - ``am0.b``, ``xl0.a``, ``xl0.b``
   * - CSR GAIA
     - RFCOMM ``7B265B0E-2232-4D45-BEF4-BB8AE62F813D``
     - **Firmware and voice-guidance updates only**, for table-set-1 devices with a CSR chip
     - ``com.csr.gaia.library.GaiaLink``, ``application.update.csr.*``

"Table set" and "protocol version" are the same split. ``CommandTableSet.TABLE_SET_1`` builds the
frame reader ``zl0.g``, which parses only ``mdr.v1.table1`` / ``mdr.v1.table2`` commands.
``TABLE_SET_2`` builds ``zl0.f``, which parses only ``mdr.v2.table1`` / ``mdr.v2.table2``
(``zl0.e`` constructor). Connection setup then runs ``fv.d`` (v1) or ``hv.e`` (v2)
(``platform/connection/connection/h1.java``, line 264). Each table set still has two command
tables: table 1 is sent as ``DATA_MDR`` and table 2 as ``DATA_MDR_NO2`` (see
:doc:`transport.md <transport>`).

Firmware update path by family (``j2objc/tandem/UpdateCapability.LibraryType``):

.. list-table::
   :header-rows: 1

   * - Table set
     - How it is chosen
     - Library
     - Source
   * - 1
     - ``FW_UPDATE`` (``0x30``): protocol < ``0x4000`` → CSR (``DeviceCapabilityTableset1.M2``),
       otherwise the module in the device's UPDATE_METHOD reply (CSR or MTK). ``VOICE_GUIDANCE``
       (``0x39``) alone: the UPDATE_METHOD module
     - ``CSR`` (GAIA), ``MTK_RHO_W_DISCONNECTION``
     - ``DeviceCapabilityTableset1Builder.b``
   * - 2
     - ``FW_UPDATE_MTK_*`` / MTK voice-guidance functions / ``SONY_VOICE_ASSISTANT`` → MTK;
       ``FW_UPDATE_TANDEM`` → Tandem; ``FW_UPDATE_USING_MC_APP`` → external app
     - ``MTK_TRANSFER_WO_DISCONNECTION``, ``TANDEM``, ``USING_MC_APP``
     - ``DeviceCapabilityTableset2Builder.d``

GAIA is opened with transport ``BT_GAIA`` (``application/update/csr/v1.java``, line 79), so its
UUID is ``7B265B0E-…``. The library's alternative, ``BT_SPP`` (``00001101-…``), is never selected.

.. _models-data-types-and-table-numbers:

Data types and table numbers
----------------------------

``message/DataType`` and ``TandemfamilyTableNumber``; jadx ``org.bson.BSON`` constants resolved
(``REGEX``=11, ``REF``=12, ``CODE``=13, ``SYMBOL``=14, ``NUMBER_INT``=16, ``TIMESTAMP``=17,
``NUMBER_LONG``=18). The table number is the data type's low nibble
(``TandemfamilyTableNumber.fromDataTypeByte``: ``b & 0x0F``). DATA is ``0x0n``, SHOT (no ACK) is
``0x1n`` and LARGE_DATA is ``0x2n``.

.. list-table::
   :header-rows: 1

   * - Table (low nibble)
     - DATA
     - SHOT
     - LARGE_DATA
     - Used by this app
   * - ``0`` TANDEM_NO1
     - ``00`` DATA
     - ``10`` SHOT
     -
     - no
   * - ``1`` ACK
     - ``01`` ACK
     -
     -
     - yes
   * - ``2`` MC_NO1
     - ``02`` DATA_MC_NO1
     - ``12`` SHOT_MC_NO1
     -
     - no
   * - ``7`` SSH
     - ``07`` DATA_SSH
     -
     - ``27`` LARGE_DATA_SSH
     - no
   * - ``8`` DJ, ``B`` LED_BULB, ``F`` PRODUCT_INTERNAL
     - (table numbers only, no DataType)
     -
     -
     - no
   * - ``9`` ICD
     - ``09`` DATA_ICD
     - ``19`` SHOT_ICD
     -
     - no
   * - ``A`` EV
     - ``0A`` DATA_EV
     - ``1A`` SHOT_EV
     -
     - no
   * - ``C`` MDR_NO1
     - ``0C`` DATA_MDR
     - ``1C`` SHOT_MDR
     - ``2C`` LARGE_DATA_MDR
     - **yes**: command table 1
   * - ``D`` COMMON
     - ``0D`` DATA_COMMON
     - ``1D`` SHOT_COMMON
     - ``2D`` LARGE_DATA_COMMON
     - no
   * - ``E`` MDR_NO2
     - ``0E`` DATA_MDR_NO2
     - ``1E`` SHOT_MDR_NO2
     -
     - **yes**: command table 2

"Used" means the app sends or parses it for headphones:

- The only types the app sends are ``DATA_MDR``, ``DATA_MDR_NO2`` and ``LARGE_DATA_MDR``, plus ACKs
  (``TandemMdrTransportImpl.n``, ``zl0.e``; LARGE_DATA only for table 1).

- Both frame readers (``zl0.f``, ``zl0.g``) send an ACK for ``DATA``, ``DATA_COMMON``,
  ``DATA_ICD``, ``DATA_EV`` and the other types, log "Unknown data type" and drop the payload.

- ``DATA_MC_NO1`` and ``DATA_SSH`` are not even listed in their switch tables.

- The v1 reader ``zl0.g`` does not handle ``LARGE_DATA_MDR`` either; only the v2 reader ``zl0.f``
  parses it as a table-1 command.

No headphone in this app uses the non-MDR tables. They belong to the shared ``tandemfamily``
library (also used by Sony's speaker and home-theatre apps), and Sound Connect holds no product
list for them: the table names (``MC`` = Music Center, ``SSH`` home theatre, ``ICD`` IC recorder,
``DJ``, ``LED_BULB``, ``EV``, ``COMMON``) are the only product information in the APK, and their
frames are ACKed and dropped. The BLE client lists matching GATT services
(``ble/client/ServiceUuid``: ``TANDEM_V2_MC_SERVICE`` ``5b833e21-…``, ``TANDEM_V1_MC_SERVICE``
``…e23``, ``TANDEM_V1_FIESTABLE_SERVICE`` ``…e24``, ``TANDEM_SSH_SERVICE`` ``…e25``), but the
headphone code opens only ``TANDEM_V2_HPC_SERVICE``.

.. _models-how-the-app-picks-the-protocol:

How the app picks the protocol
------------------------------

1. **Classic (RFCOMM).** ``l1.c`` calls ``oo0.a.d(context, address, wl0.i.f87557c)``. That list is
   ``[956C7B26… (table set 2), 96CC203E… (table set 1)]``, and the first entry found in the
   device's cached SDP UUIDs (``BluetoothDevice.getUuids()``) wins. A device advertising both UUIDs
   is therefore run as **table set 2**. Byte-reversed UUIDs
   (``E2B63C39-7DB1-3FB0-A84B-9AD4267B6C95``, ``BA69E0F5-16E3-2DB3-AD46-68503E20CC96``) are also
   accepted, as a workaround for Android returning them reversed (``oo0.a.c``). ``l1.a``/``l1.b``
   map UUID ``f87555a`` to ``zl0.c`` / ``TABLE_SET_1`` and any other UUID to ``zl0.d`` /
   ``TABLE_SET_2``.

2. **BLE (GATT).** This path is used only when both of these hold (``y0.p``):

   - the phone reports system property ``vendor.somc.qti_lea.support``
     (``platform/connection/QualcommLEAudioConnectionChecker.g``, i.e. a Sony Xperia with Qualcomm
     LE Audio);

   - the headphones advertise UUID ``443cce33-e85d-4b85-8d53-6e319ede53ae`` (``wl0.i.a()``,
     ``y0.n``).

The app then opens ``TANDEM_V2_HPC_SERVICE`` ``5b833e20-…`` (``am0.b``). It writes frames to
``TANDEM_HPC_TO_ACC`` ``5b833c60-…`` (``xl0.a.E``) and receives on ``TANDEM_HPC_FROM_ACC``
``5b833c61-…``. It always uses **``TABLE_SET_2``** (``y0.i``, ``q0.E0``). The frames are the same
``3E … 3C`` Tandem frames: ``xl0.b`` is a ``wl0.f`` transport wrapped by the same ``zl0.e``.

3. **Protocol version check.** The first message on either link is ``CONNECT_GET_PROTOCOL_INFO``.
   If the reported version is not in the app's list, setup stops with
   ``UNAVAILABLE_PROTOCOL_VERSION`` (``fv.d`` / ``hv.e``; lists below).

4. **Support functions.** The device's support-function list decides which features the app shows
   and which inquired types it uses (e.g. multipoint, speak-to-chat type 1 or 2).

.. _models-connect-sequence:

Connect sequence
~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Step
     - v1 (``fv.d.c.call``)
     - v2 (``hv.e.CallableC0719e.call``)
   * - 1
     - ``CONNECT_GET_PROTOCOL_INFO``
     - same
   * - 2
     - ``CONNECT_GET_CAPABILITY_INFO``
     - same, except for protocol ``0x03999999`` or major byte ``0x04`` (``hv.e.H``, log "MFi Not
       support device case"): ``ConnectGetCapabilityInfoWithAppType`` ``02 01 00`` (appType ``00``;
       ``iv.a.h`` → ``bridge.c.h`` → ``ve0.d.e(true)`` → ``oi0.b``), reply
       ``ConnectRetCapabilityInfoWithAppType`` ``03 01 counter len uniqueId`` (``oi0.d``, ≤ 128
       bytes; ``pg0.a`` → ``bridge.f`` → ``hv.e`` stores counter and unique ID). Setup then
       continues as for other versions
   * - 3
     - If the capability counter equals the cached one, the stored capability replies are reused
       (``fv.d.c.z``, ``hv.e`` "Omit the getting capability")
     - same
   * - 4
     - ``CONNECT_GET_DEVICE_INFO`` MODEL_NAME, FW_VERSION, SERIES_AND_COLOR_INFO, then
       INSTRUCTION_GUIDE if version ≥ ``0x5000``
     - same; INSTRUCTION_GUIDE by ``hv.d0.d`` / ``hv.d0.e``
   * - 5
     - ``CONNECT_GET_SUPPORT_FUNCTION`` (table 1 only)
     - table 1 if protocol-info byte 6 = ``00``; table 2 (``DATA_MDR_NO2``) if byte 7 = ``00``
       (``hv.e.x0``)
   * - 6
     - One capability GET per reported function
     - same

.. _models-connect-messages-byte-layouts:

Connect messages (byte layouts)
-------------------------------

``ConnectInquiredType.FIXED_VALUE`` (v2) and ``CommonCapabilityInquiredType.FIXED_VALUE`` (v1) are
both ``00``.

.. _models-v2-table-set-2:

v2 (table set 2)
~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Table
     - Bytes
     - Source
   * - GET_PROTOCOL_INFO
     - 1
     - ``00`` | ``00`` (exactly 2)
     - ``tm0.c``
   * - RET_PROTOCOL_INFO
     - 1
     - ``01`` | ``00`` | protocol version (u32 BE) | table 1 supported (EnableDisable) | table 2
       supported (EnableDisable) (exactly 8)
     - ``tm0.k``
   * - GET_CAPABILITY_INFO
     - 1
     - ``02`` | ``00``
     - ``tm0.a``
   * - RET_CAPABILITY_INFO
     - 1
     - ``03`` | ``00`` | capability counter (u8) | length n (u8) | unique ID (n bytes, read up to
       128)
     - ``tm0.e``; names from ``hv.a.j``, ``fv.d`` log text
   * - GET_DEVICE_INFO
     - 1
     - ``04`` | DeviceInfoType
     - ``tm0.b``
   * - RET_DEVICE_INFO, model name
     - 1
     - ``05`` | ``01`` | length n (u8) | name (n bytes)
     - ``tm0.i``
   * - RET_DEVICE_INFO, series and color
     - 1
     - ``05`` | ``03`` | ModelSeries (u8) | ModelColor (u8) (exactly 4)
     - ``tm0.j``
   * - GET_SUPPORT_FUNCTION
     - 1
     - ``06`` | ``00`` (exactly 2)
     - ``tm0.d``
   * - RET_SUPPORT_FUNCTION
     - 1
     - ``07`` | ``00`` | count n (u8) | n × (FunctionType (u8) | priority (u8)); length must be 3 +
       2n
     - ``tm0.l``
   * - GET_SUPPORT_FUNCTION
     - 2
     - ``06`` | ``00`` (exactly 2)
     - ``un0.a``
   * - RET_SUPPORT_FUNCTION
     - 2
     - ``07`` | ``00`` | count n | n × (FunctionType | priority); rejected if it lists both
       ``SAFE_VOLUME_CONTROL`` and ``MAX_VOLUME_LEVEL_LIMIT``
     - ``un0.b``

- **EnableDisable**: ``00`` = enabled, ``01`` = disabled, the inverted enum from
  :doc:`transport.md <transport>`. The validator accepts only those two values.

- **priority**: the second byte of each pair (``nm0.c.b``, no field name survives R8) is used only
  as an ascending sort key (``nm0.c.compareTo``) when ``DeviceCapabilityTableset2Builder`` builds
  the function list (``nm0.c.i`` → ``tableset2.p.f43357i``). The order of that list reaches only a
  debug dump (``a60.a``) and ``cz.c.b`` → ``cz.d.f54704b``, a list nothing reads; every feature
  check is a ``contains`` test (``tableset2.p.S3``, ``a60.f``). The byte changes no app behaviour.

- **DeviceInfoType**: ``01`` MODEL_NAME, ``02`` FW_VERSION, ``03`` SERIES_AND_COLOR_INFO, ``04``
  INSTRUCTION_GUIDE (``v2/table1/connect/param/DeviceInfoType``).

- **ModelSeries v2**: ``00`` none, ``10`` EXTRA_BASS, ``11`` ULT_POWER_SOUND, ``20`` HEAR, ``30``
  PREMIUM, ``40`` SPORTS, ``50`` CASUAL, ``60`` LINK_BUDS, ``70`` NECKBAND, ``80`` LINKPOD, ``90``
  GAMING (``v2/table1/connect/param/ModelSeries``).

- **ModelSeries v1**: has only ``00``, ``10``, ``20``, ``30``, ``40``, ``50``
  (``v1/table1/param/ModelSeries``).

Supported v2 protocol versions (``hv.d0.f63879b``; any other value is rejected):

::

   01000000 02000000 02000001 02001000
   03000000-03000009 03000010-03000019 03000020
   03001001-03001004
   03002000-03002009 03002012-03002019
   03003000-03003009 03003010-03003019 03003020 03003021 03003023-03003026 03003028
   03003032 03003033 03003037

Per-version fixups the app applies to replies (``hv.f0``, ``hv.b``, called from ``hv.e.f``):

.. list-table::
   :header-rows: 1

   * - Protocol version
     - Fixup
   * - ``03000000``, ``03002005``, ``03002006``
     - Remove ``AUTO_PLAY``, ``AUTO_PLAY_CANT_BE_USED_WITH_LEA_CONNECTION``,
       ``INTEGRATED_AUTO_PLAY`` from the table-1 function list
   * - ``03003002``, ``03003033``
     - Replace table-2 ``WEARING_POSITION`` with ``WEARING_POSITION_WITHOUT_FITTING_SUPPORTER``
   * - ``03003001``, ``03003013``
     - Replace the MODEL_NAME reply with ``WH-1000XM6``
   * - ``03000010``-``03000013``, ``03000018``, ``03001004``, ``03002000``
     - Sets ``tableset2.p.t()`` (``hv.d0.c`` → ``DeviceCapabilityTableset2Builder.d0``). Its one
       reader, ``leaudio.connection.f.d``, then reports the LE Audio environment as unsupported
       unless the phone is an Xperia QTI LEA phone (no compatibility-version check, see
       :ref:`ble-and-other-transports.md <ble-and-other-transports-le-audio-specifics>`); that
       result gates LE Audio feature setup (``MdrApplication``, ``MdrRemoteBaseActivity``,
       ``view.g``). Table set 1 returns false

.. _models-v1-table-set-1:

v1 (table set 1)
~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - GET_PROTOCOL_INFO
     - ``00`` | ``00``
     - ``em0.y``
   * - RET_PROTOCOL_INFO
     - ``01`` | ``00`` | protocol version (u16 BE)
     - ``em0.m2``
   * - GET_CAPABILITY_INFO
     - ``02`` | ``00``
     - ``em0.h``
   * - RET_CAPABILITY_INFO
     - ``03`` | ``00`` | capability counter (u8) | length n (u8) | unique ID (n bytes, up to 128)
     - ``em0.v1``
   * - GET_DEVICE_INFO
     - ``04`` | DeviceInfoInquiredType (``01``-``04``, as v2)
     - ``em0.k``
   * - GET_SUPPORT_FUNCTION
     - ``06`` | ``00``
     - ``em0.e0``
   * - RET_SUPPORT_FUNCTION
     - ``07`` | ``00`` | count n (u8) | n × FunctionType (u8), **no priority byte**
     - ``em0.s2``

v1 table 2 has no CONNECT group (``reference/commands.json``). Table-2 features are announced in
the single table-1 list (e.g. ``38`` PAIRING_DEVICE_MANAGEMENT_CLASSIC_BT, ``39`` VOICE_GUIDANCE).

Supported v1 protocol versions (``fv.d.f58217b``; jadx shows three as OpenCV ``Calib3d`` constants:
``CALIB_FIX_K5`` = 4096, ``CALIB_FIX_K6`` = 8192, ``CALIB_RATIONAL_MODEL`` = 16384): ``1000``,
``2000``, ``3000``, ``4000``, ``4010``, ``5000``, ``6000``, ``7000``, ``7010``.

v1 features gated on the version (``fv.d.c``):

.. list-table::
   :header-rows: 1

   * - Version
     - Feature
   * - ≥ ``2000``
     - UPDT inquiries BLE_TX_POWER, BATTERY_POWER_THRESHOLD (only with ``FW_UPDATE``)
   * - ≥ ``4000``
     - UPDT inquiry UPDATE_METHOD
   * - ≥ ``5000``
     - DEVICE_INFO INSTRUCTION_GUIDE; UPDT inquiries UNIQUE_ID_FOR_DEVICE_BINDING,
       BATTERY_POWER_THRESHOLD_FOR_INTERRUPTIONG_FW_UPDATE

.. _models-functiontype-values:

FunctionType values
~~~~~~~~~~~~~~~~~~~

v1 (``v1/table1/param/FunctionType``, one namespace):

::

   00 NO_USE                 11 BATTERY_LEVEL          12 UPSCALING_INDICATOR    13 CODEC_INDICATOR
   14 BLE_SETUP              15 LEFT_RIGHT_BATTERY_LEVEL                         17 LEFT_RIGHT_CONNECTION_STATUS
   18 CRADLE_BATTERY_LEVEL   21 POWER_OFF              22 CONCIERGE_DATA         23 TANDEM_KEEP_ALIVE
   30 FW_UPDATE              38 PAIRING_DEVICE_MANAGEMENT_CLASSIC_BT             39 VOICE_GUIDANCE
   41 VPT                    42 SOUND_POSITION         51 PRESET_EQ              52 EBB
   53 PRESET_EQ_NONCUSTOMIZABLE                        61 NOISE_CANCELLING
   62 NOISE_CANCELLING_AND_AMBIENT_SOUND_MODE          63 AMBIENT_SOUND_MODE     71 AUTO_NC_ASM
   81 NC_OPTIMIZER           92 VIBRATOR_ALERT_NOTIFICATION                      A1 PLAYBACK_CONTROLLER
   B1 TRAINING_MODE          C1 ACTION_LOG_NOTIFIER    D1 GENERAL_SETTING1       D2 GENERAL_SETTING2
   D3 GENERAL_SETTING3       E1 CONNECTION_MODE        E2 UPSCALING              F1 VIBRATOR
   F2 POWER_SAVING_MODE      F3 CONTROL_BY_WEARING     F4 AUTO_POWER_OFF         F5 SMART_TALKING_MODE
   F6 ASSIGNABLE_SETTINGS

v2 (``mdr/v2/FunctionType``; jadx could not restore the enum, so values come from its static
initializer). The byte is looked up per table (``FunctionType.fromByteCode(Table, byte)``), so
table 1 and table 2 values overlap:

Table 1:

::

   10 CONCIERGE_DATA                                   11 CONNECTION_STATUS
   12 CODEC_INDICATOR                                  13 UPSCALING_INDICATOR
   14 BLE_SETUP                                        15 TUTORIAL_CONTENTS_SELECT_ON_CONCIERGE
   16 CONNECTION_ESTABLISHED_TIME                      17 UNNECESSARY_AUTO_RECONNECTION
   18 DEVICE_SPECIAL_MODE
   19 PHONE_AND_CONNECTED_DEVICE_INFOMATION_FOR_CLASSIC
   1A TANDEM_RECONNECTION_REQUEST                      1B DISPLAY_FW_VERSION
   1C DISCONNECT_TANDEM_GATT_REQUEST                   1D RESTRICT_APP_BACKGROUND_FUNCTIONS
   20 BATTERY_LEVEL_INDICATOR                          21 LEFT_RIGHT_BATTERY_LEVEL_INDICATOR
   22 CRADLE_BATTERY_LEVEL_INDICATOR                   23 POWER_OFF
   24 AUTO_POWER_OFF                                   25 AUTO_POWER_OFF_WITH_WEARING_DETECTION
   26 POWER_SAVING_MODE_ON_OFF                         27 TANDEM_KEEP_ALIVE
   28 BATTERY_LEVEL_WITH_THRESHOLD                     29 LR_BATTERY_LEVEL_WITH_THRESHOLD
   2A CRADLE_BATTERY_LEVEL_WITH_THRESHOLD              2B BATTERY_SAFE_MODE
   2C CARING_CHARGE                                    2D BT_STANDBY
   2E STAMINA                                          2F AUTOMATIC_TOUCH_PANEL_BACKLIGHT_TURN_OFF
   30 FW_UPDATE_TANDEM                                 32 FW_UPDATE_MTK_TRANSFER_WITHOUT_DISCONNECTION
   34 FW_UPDATE_MTK_TRANSFER_WITHOUT_DISCONNECTION_AUTO_UPDATE
   35 FW_UPDATE_MTK_TRANSFER_WITH_REPAIR_MODE
   36 FW_UPDATE_MTK_TRANSFER_WITH_AC_CONNECTION_CHECK  37 FW_UPDATE_TANDEM_TRANSFER_USING_COMMON_TABLE
   38 FW_UPDATE_USING_MC_APP                           40 TWS_SUPPORTS_A2DP_LEA_UNI_LEA_BROAD_WITH_CTKD
   41 HBS_SUPPORTS_A2DP_LEA_UNI_LEA_BROAD_WITH_CTKD    42 CLASSIC_ONLY_LE_CLASSIC_SETTING
   43 TWS_SUPPORTS_LEA_UNI_LEA_BROAD                   44 CHANGE_TANDEM_CONNECTION_PROFILE_FOR_ANDROID
   45 BGM_MODE_CANT_BE_USED_WITH_LEA_CONNECTION        46 HEAD_TRACKER_CANT_BE_USED_WITH_LEA_CONNECTION
   47 PAIRING_DEVICE_MANAGEMENT_CANT_BE_USED_WITH_LEA_CONNECTION
   48 SOUND_AR_CANT_BE_USED_WITH_LEA_CONNECTION
   49 AUTO_PLAY_CANT_BE_USED_WITH_LEA_CONNECTION
   4A GATT_CONNECTABLE_CANT_BE_USED_WITH_LEA_CONNECTION
   4B SOUND_AR_OPTIMIZATION_CANT_BE_USED_WITH_LEA_CONNECTION
   4C QUICK_ACCESS_CANT_BE_USED_WITH_LEA_CONNECTION
   4D CONNECTION_MODE_CANT_BE_USED_WITH_LEA_CONNECTION
   4E VOICE_ASSISTANT_SETTINGS_CANT_BE_USED_WITH_LEA_CONNECTION
   4F VOICE_ASSISTANT_WAKE_WORD_CANT_BE_USED_WITH_LEA_CONNECTION50 PRESET_EQ
   51 EBB                                              52 PRESET_EQ_NON_CUSTOMIZABLE
   53 PRESET_EQ_AND_ULT_MODE                           54 SOUND_EFFECT
   55 CUSTOM_EQ                                        56 TURN_KEY_EQ
   57 PRESET_EQ_AND_ERRORCODE                          58 ULT_SOUND_EFFECT_ASSIGN
   59 CUSTOMIZABLE_SOUND_EFFECT                        5A LR_BALANCE_CORRECTION
   5B TURN_KEY_EQ_CONTROLLER                           5C PRESET_EQ_AND_ULT_TYPE_B_AND_ERRORCODE
   61 NOISE_CANCELLING_ONOFF
   62 NOISE_CANCELLING_ONOFF_AND_AMBIENT_SOUND_MODE_ONOFF
   63 NOISE_CANCELLING_DUAL_SINGLE_OFF_AND_AMBIENT_SOUND_MODE_ONOFF
   64 NOISE_CANCELLING_ONOFF_AND_AMBIENT_SOUND_MODE_LEVEL_ADJUSTMENT
   65 NOISE_CANCELLING_DUAL_SINGLE_OFF_AMBIENT_SOUND_MODE_LEVEL_ADJUSTMENT66 AMBIENT_SOUND_MODE_ONOFF
   67 AMBIENT_SOUND_MODE_LEVEL_ADJUSTMENT
   68 MODE_NC_ASM_NOISE_CANCELLING_DUAL_AUTO_AMBIENT_SOUND_MODE_LEVEL_ADJUSTMENT
   69 AMBIENT_SOUND_CONTROL_MODE_SELECT
   6A MODE_NC_ASM_NOISE_CANCELLING_DUAL_SINGLE_AMBIENT_SOUND_MODE_LEVEL_ADJUSTMENT
   6B MODE_NC_ASM_NOISE_CANCELLING_DUAL_AMBIENT_SOUND_MODE_LEVEL_ADJUSTMENT
   6C MODE_NC_NCSS_ASM_NOISE_CANCELLING_DUAL_AMBIENT_SOUND_MODE_LEVEL_ADJUSTMENT_WITH_TEST_MODE
   6D MODE_NC_ASM_NOISE_CANCELLING_DUAL_AMBIENT_SOUND_MODE_LEVEL_ADJUSTMENT_NOISE_ADAPTATION
   70 AUTO_NCASM
   71 ADAPTIVE_CONTROL_WITH_PARAMETER_NOTIFICATION     72 HEART_RATE_SENSOR_SETTING
   73 HEART_RATE_PROFILE_SETTING                       74 HEART_RATE_SENSOR_TEST
   75 HEART_RATE_SENSOR_GREEN_LIGHT                    76 HEART_RATE_SENSOR_INFORMATION
   80 NC_OPTIMIZER_PERSONAL_BAROMETRIC                 81 NC_OPTIMIZER_PERSONAL
   82 NC_OPTIMIZER_BAROMETRIC                          83 SOUND_FIELD_OPTIMIZATION
   84 TV_SOUND_BOOSTER                                 90 FIXED_MESSAGE
   91 VIBRATOR_ALERT_NOTIFICATION                      92 FIXED_MESSAGE_WITH_LR_SELECTION
   93 VOICE_ASSISTANT_ALERT_NOTIFICATION               94 LE_AUDIO_ALERT_NOTIFICATION
   A1 PLAYBACK_CONTROLLER_WITH_CALL_VOLUME_ADJUSTMENT
   A2 PLAYBACK_CONTROLLER_WITH_CALL_VOLUME_ADJUSTMENT_AND_MUTE
   A3 PLAYBACK_CONTROLLER_WITH_CALL_VOLUME_ADJUSTMENT_AND_FUNCTION_CHANGE
   A4 PLAYBACK_CONTROLLER_WITH_FUNCTION_CHANGE
   B0 SAR                                              B1 AUTO_PLAY
   B2 GATT_CONNECTABLE                                 B3 SAR_OPTIMIZATION_COMPASS_ACCEL_TYPE
   B5 HEAD_TRACKER_COMPASS_ACCEL_TYPE                  B6 SAR_OPTIMIZATION_ACCEL_TYPE
   B7 HEAD_TRACKER_ACCEL_TYPE                          B8 INTEGRATED_AUTO_PLAY
   C1 ACTION_LOG_NOTIFIER                              C2 TIME_SERIES_OPERATIONLOG_NOTIFIER
   C3 SOUND_DROPOUT_NOTIFIER                           D1 GENERAL_SETTING_1
   D2 GENERAL_SETTING_2                                D3 GENERAL_SETTING_3
   D4 GENERAL_SETTING_4
   E1 CONNECTION_MODE_SOUND_QUALITY_CONNECTION_QUALITY
   E2 UPSCALING_AUTO_OFF
   E3 CONNECTION_MODE_SOUND_QUALITY_SOUND_WITH_LDAC_STATUS_QUALITY_CONNECTION_QUALITY
   E4 BGM_MODE_SMALL_MIDDLE_LARGE                      E5 UPMIX_CINEMA
   E6 LISTENING_OPTION                                 E7 CONNECTION_MODE_CLASSIC_AUDIO_LE_AUDIO
   E8 VOICE_CONTENTS                                   E9 SOUND_LEAKAGE_REDUCTION
   EA LISTENING_OPTION_ASSIGN_CUSTOMIZABLE             EB BGM_MODE_SMALL_MIDDLE_LARGE_AND_ERRORCODE
   EC UPMIX_SERIES                                     ED UPSCALING_AUTO_OFF_WITH_STATUS_DISABLE_REASON
   EE AUDIO_360_UPMIX_OPTIMIZATION                     EF AUDIO_360_UPMIX_HEADTRACKING
   F0 VIBRATOR_ON_OFF
   F1 PLAYBACK_CONTROL_BY_WEARING_REMOVING_HEADPHONE_ON_OFF
   F2 SMART_TALKING_MODE_TYPE1                         F3 ASSIGNABLE_SETTING
   F4 VOICE_ASSISTANT_SETTINGS                         F5 VOICE_ASSISTANT_WAKE_WORD_ON_OFF
   F6 WEARING_STATUS_DETECTOR                          F7 EARPIECE_SELECTION
   F8 CALL_SETTINGS                                    F9 RESET_SETTINGS
   FA AUTO_VOLUME                                      FB FACE_TAP_TEST_MODE
   FC SMART_TALKING_MODE_TYPE2                         FD QUICK_ACCESS
   FE ASSIGNABLE_SETTING_WITH_LIMITATION               FF HEAD_GESTURE_ON_OFF_TRAINING

Table 2:

::

   20 AUTO_STANDBY                                     21 CHARGE_IN_USE
   22 CARING_CHARGE_WITH_THRESHOLD                     23 USB_SUBMERSION
   24 USB_OVERHEAT_DETECTION                           30 PAIRING_DEVICE_MANAGEMENT_CLASSIC_BT
   31 SOURCE_SWITCH_CONTROL
   32 PAIRING_DEVICE_MANAGEMENT_WITH_BLUETOOTH_CLASS_OF_DEVICE_CLASSIC_BT
   33 PAIRING_DEVICE_MANAGEMENT_WITH_BLUETOOTH_CLASS_OF_DEVICE_CLASSIC_LE34 MUSIC_HAND_OVER_SETTING
   35 PAIRING_DEVICE_MANAGEMENT_WITH_BLUETOOTH_CLASS_OF_DEVICE_CLASSIC_BT_WITH_DISABLE_REASON
   36 PAIRING_DEVICE_MANAGEMENT_WITH_BLUETOOTH_CLASS_OF_DEVICE_CLASSIC_LE_WITH_DISABLE_REASON
   40 VOICE_GUIDANCE_SETTING_MTK_TRANSFER_WITHOUT_DISCONNECTION_NOT_SUPPORT_LANGUAGE_SWITCH
   41 VOICE_GUIDANCE_SETTING_MTK_TRANSFER_WITHOUT_DISCONNECTION_SUPPORT_LANGUAGE_SWITCH
   42 VOICE_GUIDANCE_SETTING_MTK_TRANSFER_WITHOUT_DISCONNECTION_SUPPORT_LANGUAGE_SWITCH_AND_VOLUME_ADJUSTMENT
   43 VOICE_GUIDANCE_VOLUME_SETTING_MTK_FIXED_TO_5_STEPS
   44 VOICE_GUIDANCE_SETTING_SUPPORT_LANGUAGE_SWITCH   45 VOICE_GUIDANCE_SETTING_ONLY_ON_OFF_SWITCH
   46 VOICE_GUIDANCE_BATTERY_LEVEL_VOICE               47 VOICE_GUIDANCE_POWER_ON_OFF_SOUND
   48 VOICE_GUIDANCE_SOUND_EFFECT_ULT_BEEP_ON_OFF      50 SAFE_LISTENING_HBS_1
   51 SAFE_LISTENING_TWS_1                             52 SAFE_LISTENING_HBS_2
   53 SAFE_LISTENING_TWS_2                             54 SAFE_VOLUME_CONTROL
   55 MAX_VOLUME_LEVEL_LIMIT                           60 LE_AUDIO_CONNECTION_STATE_NOTIFICATION
   61 LE_AUDIO_SWITCH_SUPPORTED_COMPATIBILITY          62 LE_AUDIO_CONNECTION_MODE
   63 GET_IDENTITY_RESOLVING_KEY                       64 PAS_SUPPORTS_A2DP_LEA_UNI_LEA_BROAD_WITH_CTKD
   6E HEART_RATE_SENSOR_DATA_FOR_WELVI_CANT_BE_USED_WITH_LEA_CONNECTION
   6F LINK_AUTO_SWITCH_CANT_BE_USED_WITH_LEA_CONNECTION
   70 DJ_CONTROL                                       71 ILLUMINATION
   72 KARAOKE                                          73 DJ_CONTROL_WITH_STATUS_DISABLE_REASON
   74 KARAOKE_WITH_STATUS_DISABLE_REASON               75 LIVE_KARAOKE
   76 AURACAST_RECEIVER_ASSISTANT
   77 AURACAST_RECEIVER_ASSISTANT_CAN_NOT_BE_USED_WITH_CLASSIC_ONLY
   F0 WEARING_STATUS_CHECKER                           F1 REPEAT_TAP_TRAINING_MODE
   F2 QUICK_ACCESS_EASY_SETTING                        F3 AUTO_VOLUME_OPTIMIZER
   F4 AUTO_VOLUME_WITH_LIMITATION                      F5 SONY_VOICE_ASSISTANT
   F6 WEARING_POSITION                                 F7 LINK_AUTO_SWITCH_FOR_SPEAKER
   F8 LINK_AUTO_SWITCH_FOR_HEADSETS                    F9 MIC_ON_OFF_BY_HEADPHONE_OPERATION
   FA FUNCTION_CHANGE                                  FB USB_BROWSER
   FC LIGHTING_MODE
   FD VOICE_ASSISTANT_WITH_SPECIFIC_SETUP_LINK_SUPPORT
   FE LIGHTING_DEFAULT_COLOR                           FF WEARING_POSITION_WITHOUT_FITTING_SUPPORTER

.. _models-models:

Models
------

The app's strings name few models (dex strings: WH-1000XM3/4/5/6, WF-1000XM3/4/5/6, WF-1000X,
WF-SP700N, WF-H800, WH-H810, WH-H910N, WI-1000XM2, WI-SP600N, LinkBuds family). Device support
otherwise comes from what the headphones report. ``assets/model_info_list_for_debug.json`` holds
only debug cloud metadata (``model_id``, ``model_number``, colors, image URLs) for WF-1000XM4 and
WF-C500; it has no protocol information. "How determined" is one of:

- **code**: a class ties the model to a table set or version.

- **deduced**: the model appears only next to enums or names that exist only in v2.

- **external**: a ``RET_PROTOCOL_INFO`` reply captured from real headphones by another project.
  Each captured version was checked against the app's accepted-version lists above. Sources:
  Gadgetbridge (GB) comments in ``SonyHeadphonesProtocol.java``;
  `ncr/omarchy-headphones PROTOCOL.md <https://github.com/ncr/omarchy-headphones/blob/main/PROTOCOL.md>`__
  (ncr);
  `Omega-Destroyer/PairFree WH-1000XM4 report <https://github.com/Omega-Destroyer/PairFree/blob/main/data/sony/reports/WH-1000XM4_3.0.1.txt>`__
  and
  `Omega-Destroyer/PairFree docs/sony/PROTOCOL.md <https://github.com/Omega-Destroyer/PairFree/blob/main/docs/sony/PROTOCOL.md>`__
  (PairFree).

The protocol version is per firmware, not per model (WH-1000XM5 reports ``03000000`` on 1.1.3 and
``03002016`` on the unit ncr captured), so "Protocol version" lists captured values with their
firmware.

.. list-table::
   :header-rows: 1

   * - Model
     - Table set / protocol
     - Protocol version (firmware)
     - How determined
   * - WH-1000XM3
     - 1 (v1)
     - ``4010``
     - **external**: GB ``01 00 40 10``; SonyHeadphonesClient, written on a WH-1000XM3, uses only
       the v1 UUID. In the app: only ``SlDummyData`` (debug)
   * - WH-1000XM4
     - 1 (v1)
     - ``7000`` (3.0.1)
     - **external**: ncr (``01 00 70 00``, v1 UUID ``96cc203e-…``) and PairFree
       (``connect_ret_protocol_info 00 70 00``, firmware 3.0.1); GB added it as a
       ``SonyProtocolImplV1`` case (``d23b0a5b8``). In the app: ``DeviceState.g`` (firmware gate
       "0.0.0")
   * - WH-1000XM5
     - 2 (v2), BLE capable
     - ``03000000`` (1.1.3), ``03002016``
     - **external**: GB ``01 00 03 00 00 00 00 00``; ncr ``01 00 03 00 20 16 00 00``. Also
       ``LE_WH-1000XM5`` (``kmp/autoplay/core/devices/KnownDeviceNames``)
   * - WH-1000XM6
     - 2 (v2), BLE capable
     - ``03003001``, ``03003013``
     - code: ``hv.b`` (v2 setup) renames MODEL_NAME to ``WH-1000XM6`` for exactly these versions.
       ``YhBadgeDeviceNameCorrector`` maps reported name ``WH-1000XM`` → ``WH-1000XM6``. Also
       ``LE_WH-1000XM6``
   * - WF-1000XM3
     - 1 (v1)
     - see Hardware verification
     - code: ``DeviceCapabilityTableset1.n0`` (keep-alive for WF-1000XM3, WF-H800);
       ``DeviceState.g`` gate "3.0.0"
   * - WF-1000XM4
     - 2 (v2)
     - ``01000000`` (1.1.5)
     - **external**: GB ``01 00 01 00 00 00 00 00`` (first entry in the app's v2 list, both tables
       enabled). In the app: ``automagic.a`` (update-info request ID)
   * - WF-1000XM5
     - 2 (v2), BLE capable
     - ``03001004`` (2.0.1)
     - **external**: GB ``01 00 03 00 10 04 00 00``; PairFree reports table set 2 on 6.1.0 over
       RFCOMM and over the GATT route. Also ``LE_WF-1000XM5``
   * - WF-1000XM6
     - 2 (v2), BLE capable
     - see Hardware verification
     - **external**: PairFree records table set 2 (service ``956C7B26``) on firmware 2.0.5. Also
       ``LE_WF-1000XM6``, ``HelpLinkModel``
   * - LinkBuds
     - 2 (v2), BLE capable
     - ``02001000`` (1.0.3)
     - **external**: GB ``01 00 02 00 10 00 00 00``. Also ``LE_LinkBuds``
   * - LinkBuds S
     - 2 (v2), BLE capable
     - ``03000007`` (2.0.2)
     - **external**: GB ``01 00 03 00 00 07 00 00``
   * - LinkBuds UC, Open, Fit, Clip, Speaker
     - 2 (v2), BLE capable
     - see Hardware verification
     - deduced: ``LE_…`` names in ``KnownDeviceNames`` (Auto Play, a v2-only function ``B1``);
       ModelSeries ``LINK_BUDS`` (``60``) exists only in v2
   * - ULT series (ULT Wear etc.)
     - 2 (v2)
     - see Hardware verification
     - deduced: ModelSeries ``ULT_POWER_SOUND`` (``11``) and functions ``PRESET_EQ_AND_ULT_MODE``,
       ``ULT_SOUND_EFFECT_ASSIGN``, ``VOICE_GUIDANCE_SOUND_EFFECT_ULT_BEEP_ON_OFF`` exist only in
       v2. No ULT model name appears in the app
   * - WH-CH520
     - 2 (v2)
     - ``03001001``
     - **external**: ncr ``01 00 03 00 10 01 00 00``
   * - WH-CH720N
     - 2 (v2)
     - ``03001002``
     - **external**: ncr ``01 00 03 00 10 02 00 00``, v2 UUID ``956c7b26-…``
   * - WF-SP800N
     - 1 (v1)
     - ``7000`` (1.0.1)
     - **external**: GB ``01 00 70 00``
   * - WI-SP600N
     - 1 (v1)
     - ``4010``
     - **external**: GB ``01 00 40 10``. In the app: ``feature/generalsetting/b`` (general setting
       1 is an assignable button)
   * - WF-1000X, WF-SP700N
     - 1 (v1), CSR/GAIA firmware update
     - see Hardware verification
     - code: ``UpdateCapability.f44044h``, read only by the CSR branch of
       ``DeviceCapabilityTableset1Builder.b`` (TWS flag) and ``CsrFwUpdateFragment``. ``csr.q1.Q1``
       special-cases WF-1000X firmware 2.0.0
   * - WF-H800
     - 1 (v1)
     - see Hardware verification
     - code: ``DeviceCapabilityTableset1.n0``
   * - WI-1000XM2, WH-H910N, WH-H810
     - see Hardware verification
     - see Hardware verification
     - the app names them only in ``DeviceState.g``, a firmware gate (EQ/upscaling) that runs for
       both table sets

In practice a client should check the advertised SDP UUIDs (``956C7B26…`` → v2, ``96CC203E…`` →
v1), then send ``CONNECT_GET_PROTOCOL_INFO`` in that version's form and read the version. MDR over
GATT (ATT MTU, ``WRITABLE_VALUE_LENGTH``, ``DETERMINE_MTU``, write queue) is documented in
:ref:`ble-and-other-transports.md <ble-and-other-transports-ble-tandem-mdr-over-gatt>`.

.. _models-hardware-verification:

Hardware verification
---------------------

Per-device values no app code or published capture gives. Frames per
:doc:`transport.md <transport>` (``3E | 0C | seq | len u32 BE | payload | sum | 3C``, sequence
``00``).

.. list-table::
   :header-rows: 1

   * - #
     - What to verify
     - How
     - Outcome → meaning
   * - 1
     - Table set of WI-1000XM2, WH-H910N, WH-H810 (and confirmation for any model above)
     - SDP browse (``sdptool records <addr>``) for the MDR service UUIDs
     - ``96CC203E-5068-46AD-B32D-E316F5E069BA`` only → table set 1;
       ``956C7B26-D49A-4BA8-B03F-B17D393CB6E2`` present → table set 2 (the app prefers it)
   * - 2
     - Protocol version of WF-1000XM3, WF-1000XM6, WF-1000X, WF-SP700N, WF-H800, WI-1000XM2,
       WH-H910N, WH-H810, LinkBuds UC/Open/Fit/Clip/Speaker, ULT series
     - On the MDR RFCOMM channel: ``3E 0C 00 00 00 00 02 00 00 0E 3C``
       (``CONNECT_GET_PROTOCOL_INFO``, ``00 00``)
     - Payload ``01 00 hi lo`` (4 bytes) → v1 version ``hilo``, must be in the v1 list;
       ``01 00 v3 v2 v1 v0 t1 t2`` (8 bytes) → v2 version, must be in ``hv.d0.f63879b``,
       ``t1``/``t2`` = ``00`` table enabled. A version outside the lists is a device Sound Connect
       13.4.0 refuses (``UNAVAILABLE_PROTOCOL_VERSION``)
   * - 3
     - Support-function list for the advertisement-bit study in
       :ref:`ble-and-other-transports.md <ble-and-other-transports-hardware-verification>`
     - ``3E 0C 00 00 00 00 02 06 00 14 3C`` (table 1); v2 table 2:
       ``3E 0E 00 00 00 00 02 06 00 16 3C``
     - ``07 00 n`` + n pairs (v2) or n bytes (v1)
