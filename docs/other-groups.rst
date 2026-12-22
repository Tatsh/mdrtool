.. _other-groups-log-lea-sarautoplay-safelistening-party:

LOG, LEA, SAR_AUTO_PLAY, SAFE_LISTENING, PARTY
==============================================

Unverified against hardware; read from Sound Connect 13.4.0. Notation: ``ED`` = ``EnableDisable``
and ``OO`` = ``OnOffSettingValue``, both inverted (``00`` enable/on, ``01`` disable/off, see
``docs/transport.md``). ``str`` = ``u8 length | bytes``. Multi-byte integers are big-endian.

On v2 the inquired type of most features follows from the support-function byte the headphones
announce (``CONNECT_RET_SUPPORT_FUNCTION``); the "Function" columns give that byte.

.. list-table::
   :header-rows: 1

   * - Group
     - Table
     - v1
     - v2
   * - LOG
     - 1
     - ``C4``, ``C9``
     - ``C4``, ``C9``
   * - LEA
     - 1
     - —
     - ``40``–``4D``
   * - SAR_AUTO_PLAY
     - 1
     - — (v1 has SPORTS at ``B0``)
     - ``B0``–``B9``
   * - SAFE_LISTENING
     - 2
     - —
     - ``50``–``5B``
   * - LEA
     - 2
     - —
     - ``60``–``69``
   * - PARTY
     - 2
     - —
     - ``70``–``7D``

.. _other-groups-log-table-1:

LOG (table 1)
-------------

.. list-table::
   :header-rows: 1

   * - Opcode
     - Name
   * - ``0xC4``
     - LOG_SET_STATUS
   * - ``0xC9``
     - LOG_NTFY_PARAM

No GET/RET exist in either generation.

.. _other-groups-v1-v1table1paramloginquiredtype-00-nouse-01-actionlognotifier-function-0xc1:

v1 (``00`` NO_USE, ``01`` ACTION_LOG_NOTIFIER; function ``0xC1``)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

   SET:  C4 | 01 | 00                     enable (CommonStatus ENABLE)
   NTFY: C9 | 01 | len u16 | text         len 1–65535; the app's default body is "{}" (JSON)

.. _other-groups-v2-v2table1logparamloginquiredtype:

v2
~~

.. list-table::
   :header-rows: 1

   * - Type
     - Name
     - Function
   * - ``00``
     - ACTION_LOG_NOTIFIER
     - ``0xC1``
   * - ``01``
     - TIME_SERIES_OPERATIONLOG_NOTIFIER
     - ``0xC2``
   * - ``02``
     - SOUND_DROPOUT_NOTIFIER
     - ``0xC3``

::

   SET:  C4 | 00 | 00                                     enable action log      (only ENABLE validates)
   SET:  C4 | 01 | 00                                     enable time-series log
   NTFY: C9 | 00 | len u16 | text
   NTFY: C9 | 01 | key str | value str | n u8 | n × (subKey str | subValue str)
   NTFY: C9 | 02 | b2 b3 | len u16 | len bytes             total = len + 6

- Time-series strings: key/value 0–64 bytes, sub-key/sub-value 1–64 bytes.

- App use: analytics only. Type ``00`` text is forwarded as ``RECEIVED_MDR_DEVICE_LOG``; type
  ``01`` becomes ``RECEIVED_MDR_OPERATION_LOG``. Type ``02`` is parsed but nothing consumes it:
  bytes 2–3 and the payload are only length-checked. There is no SET for type ``02``:
  ``C4 | 02 | …`` is handled as action-log, which requires byte 1 = ``00``, so the app can
  never enable it. The headphones announce function ``0xC3`` and send ``C9 02`` on their own.

- Only ENABLE (``00``) validates in either SET. The app never turns logs off.

.. _other-groups-lea-table-1-le-audio:

LEA, table 1 (LE Audio)
-----------------------

.. list-table::
   :header-rows: 1

   * - Opcode
     - Name
   * - ``0x40``
     - LEA_GET_CAPABILITY
   * - ``0x41``
     - LEA_RET_CAPABILITY
   * - ``0x42``
     - LEA_GET_STATUS
   * - ``0x43``
     - LEA_RET_STATUS
   * - ``0x45``
     - LEA_NTFY_STATUS
   * - ``0x46``
     - LEA_GET_PARAM
   * - ``0x47``
     - LEA_RET_PARAM
   * - ``0x48``
     - LEA_SET_PARAM
   * - ``0x49``
     - LEA_NTFY_PARAM
   * - ``0x4A``
     - LEA_GET_EXTENDED_PARAM
   * - ``0x4B``
     - LEA_RET_EXTENDED_PARAM
   * - ``0x4C``
     - LEA_SET_EXTENDED_PARAM
   * - ``0x4D``
     - LEA_NTFY_EXTENDED_PARAM

``0x4A``–``0x4D`` (EXTENDED_PARAM) have no message in this app. For the "can't be used with LEA"
types the app rejects every payload, returning ``false`` for all cases. GET is only checked for
being 2 bytes (``4A | type``). These types are inferred and have no decoder.

.. _other-groups-inquired-types:

Inquired types
~~~~~~~~~~~~~~

The confirmed enum is partial (its ``OUT_OF_RANGE`` is ``0x0B``); the rest are inferred. The app
checks the type byte literally: table 1 ``0D``, ``0E``, ``0F``; table 2 ``00``, ``01``, ``03``,
``04``.

.. list-table::
   :header-rows: 1

   * - Type
     - Meaning
     - Function
   * - ``00``
     - TWS supports A2DP + LEA unicast + broadcast with CTKD
     - ``0x40``
   * - ``01``
     - HBS (headband) same
     - ``0x41``
   * - ``02``
     - TWS_SUPPORTS_LEA_UNI_LEA_BROAD
     - ``0x43``
   * - ``0C``
     - Classic-only / LE+Classic setting
     - ``0x42``
   * - ``0D``
     - execute tandem target change (notify)
     - —
   * - ``0E``
     - change tandem connection profile (Android)
     - ``0x44``
   * - ``0F``
     - notify disconnecting tandem
     - —
   * - ``F5``–``FF``
     - "*X* can't be used with LEA connection"
     - ``0x45``–``0x4F`` (type = function + ``0xB0``)

"Can't be used" types: ``F5`` BGM mode, ``F6`` head tracker, ``F7`` pairing-device management,
``F8`` Sound AR, ``F9`` auto play, ``FA`` GATT connectable, ``FB`` Sound AR optimization, ``FC``
quick access, ``FD`` connection mode, ``FE`` voice-assistant settings, ``FF`` voice-assistant wake
word. ``F7`` is inferred (table-1 function ``0x47`` ↔ type 247); the others are confirmed.

.. _other-groups-tws-hbs-le-audio-info-types-00-01-02:

TWS / HBS LE Audio info (types ``00``, ``01``, confirmed ``02``)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

   GET:  40 | t
   RET:  41 | 00 | deviceUniqueId[17] | bdAddressLeLeft[17] | bdAddressLeRight[17]       (53 bytes)
   RET:  41 | 01 | deviceUniqueId[17] | bdAddressLe[17]                                  (36 bytes)
   GET:  42 | t
   RET/NTFY: 43|45 | 00 | commonStatus ED | leftStreaming | rightStreaming              (5 bytes)
   RET/NTFY: 43|45 | 01 | commonStatus ED | streaming                                    (4 bytes)
   GET:  46 | t
   RET:  47 | t | pairedHistory                                                          (3 bytes)

The 17-byte fields are fixed-length ASCII (e.g. ``XX:XX:XX:XX:XX:XX``).

.. list-table::
   :header-rows: 1

   * - Enum
     - Values
   * - LEAStreamingStatus
     - ``00`` POWER_OFF, ``01`` NONE, ``02`` VIA_A2DP, ``03`` VIA_LE_AUDIO
   * - LEAPairedHistory
     - ``00`` BOTH_CLASSIC_BT_BLE, ``01`` ONLY_CLASSIC_BT, ``02`` ONLY_BLE

.. _other-groups-classic-only-leclassic-setting-type-0c:

Classic-only / LE+Classic setting (type ``0C``)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

   GET:  42 | 0C              RET/NTFY: 43|45 | 0C | ED
   GET:  46 | 0C              RET/NTFY: 47|49 | 0C | leAudio OO
   SET:  48 | 0C | leAudio OO | changeType                                   (4 bytes)

**changeType**: ``00`` setting and connection-method change (sent when LE is supported), ``01``
setting change only. The headphones answer with ALERT-group confirmation dialogs, outside this
group. UI: LE Audio / Classic connection-mode setting.

.. _other-groups-tandem-link-management-types-0d-0e-0f:

Tandem link management (types ``0D``, ``0E``, ``0F``)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

   NTFY: 49 | 0D                                   (2 bytes) app disconnects from the current tandem target
   NTFY: 49 | 0E | connectionType | bdAddress[17]  (20 bytes) switch the control link
   NTFY: 49 | 0F                                   (2 bytes) headphones are about to drop the tandem link

**connectionType**: ``00`` SPP, ``01`` BLE GATT.

.. _other-groups-cant-be-used-with-lea-types-f5ff:

"Can't be used with LEA" types (``F5``–``FF``)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

   GET:  42 | t
   RET/NTFY: 43|45 | t | unavailableReason                 (3 bytes)

**UnavailableReason**: ``00`` UNAVAILABLE_BY_LE_AUDIO_PRIOR, ``01`` UNAVAILABLE, ``02``
UNAVAILABLE_BY_LE_AUDIO_SWITCH_ON.

Quick access (``FC``) and voice-assistant settings (``FE``) have richer confirmed forms:

::

   RET:  41 | FC | QuickAccessKey | Type | n | n bytes
   RET:  41 | FE | VoiceAssistantKeyType
   RET/NTFY: 43|45 | FC | unavailableReason | n | n × (functionId u8 | ED)

QuickAccessKey: ``00`` L_R_KEY, ``01`` NC_AMB_KEY, ``02`` FIXED_QUICK_ACCESS_KEY. Type: ``00``
TOUCH_SENSOR, ``01`` BUTTON, ``02`` FACE_TAP. VoiceAssistantKeyType: ``00`` FIXED_BUTTON, ``01``
TOUCH_SENSOR_CONTROL_PANEL, ``02`` ASSIGNABLE_BUTTON, ``03`` ASSIGNABLE_SENSOR. UI: greys
out the feature and explains why.

.. _other-groups-lea-table-2:

LEA, table 2
------------

.. list-table::
   :header-rows: 1

   * - Opcode
     - Name
   * - ``0x60``
     - LEA_GET_CAPABILITY
   * - ``0x61``
     - LEA_RET_CAPABILITY
   * - ``0x62``
     - LEA_GET_STATUS
   * - ``0x63``
     - LEA_RET_STATUS
   * - ``0x65``
     - LEA_NTFY_STATUS
   * - ``0x66``
     - LEA_GET_PARAM
   * - ``0x67``
     - LEA_RET_PARAM
   * - ``0x68``
     - LEA_SET_PARAM
   * - ``0x69``
     - LEA_NTFY_PARAM

.. list-table::
   :header-rows: 1

   * - Type
     - Meaning
     - Function
   * - ``00``
     - LE Audio connection-state notification (app → device)
     - ``0x60``
   * - ``01``
     - LE Audio switch-supported compatibility
     - ``0x61``
   * - ``02``
     - LE_AUDIO_CONNECTION_MODE_WITH_BT_RECONNECTION
     - ``0x62``
   * - ``03``
     - get identity resolving key
     - ``0x63``
   * - ``04``
     - PAS (party speaker) supports A2DP + LEA with CTKD
     - ``0x64``
   * - ``FE``
     - link auto switch can't be used with LEA
     - ``0x6F``

::

   SET:  68 | 00 | connectionState | bdAddress[17]          (20 bytes; no reply awaited)
   GET:  60 | 01      RET: 61 | 01 | switchSupportedCompatibilityVersion u8
   GET:  60 | 02      RET: 61 | 02 | n | n × ConnectionMode
   GET:  62 | 02      RET/NTFY: 63|65 | 02 | ED
   GET:  66 | 02      RET: 67 | 02 | ConnectionMode
   SET:  68 | 02 | ConnectionMode                          NTFY: 69 | 02 | ConnectionMode | ConnectionResult
   GET:  66 | 03      RET: 67 | 03 | irk[16]                                     (18 bytes)
   GET:  60 | 04      RET: 61 | 04 | deviceUniqueId[17] | bdAddressLe[17]
   GET:  62 | 04      RET/NTFY: 63|65 | 04 | commonStatus ED | streaming
   GET:  66 | 04      RET: 67 | 04 | pairedHistory
   GET:  62 | FE      RET/NTFY: 63|65 | FE | unavailableReason

.. list-table::
   :header-rows: 1

   * - Enum
     - Values
   * - LEAConnectionState (``00`` SET)
     - ``00`` CONNECTING, ``01`` CONNECTED, ``02`` DISCONNECTING, ``03`` DISCONNECTED
   * - ConnectionMode
     - ``00`` HIGH_RELIABILITY, ``01`` LOW_LATENCY, ``02`` LOW_LATENCY_WITH_EQ_RESTRICTION
   * - ConnectionResult
     - ``00`` SUCCESS, ``01`` ERROR_CONNECTION_LEFT, ``02`` ERROR_CONNECTION_RIGHT

The IRK is the headphones' Bluetooth identity resolving key (used by the app to recognise the
device's LE address). Function ``0x6E``
``HEART_RATE_SENSOR_DATA_FOR_WELVI_CANT_BE_USED_WITH_LEA_CONNECTION`` exists only as a function-type
entry: neither the confirmed table-2 inquired type (``02``, ``FE`` only) nor the inferred set (types
``00``, ``01``, ``03``, ``04``) defines an inquired type or message for it.

.. _other-groups-sarautoplay-v2-table-1:

SAR_AUTO_PLAY (v2 table 1)
--------------------------

.. list-table::
   :header-rows: 1

   * - Opcode
     - Name
   * - ``0xB0``
     - SAR_AUTO_PLAY_GET_CAPABILITY
   * - ``0xB1``
     - SAR_AUTO_PLAY_RET_CAPABILITY
   * - ``0xB2``
     - SAR_AUTO_PLAY_GET_STATUS
   * - ``0xB3``
     - SAR_AUTO_PLAY_RET_STATUS
   * - ``0xB5``
     - SAR_AUTO_PLAY_NTFY_STATUS
   * - ``0xB6``
     - SAR_AUTO_PLAY_GET_PARAM
   * - ``0xB7``
     - SAR_AUTO_PLAY_RET_PARAM
   * - ``0xB8``
     - SAR_AUTO_PLAY_SET_PARAM
   * - ``0xB9``
     - SAR_AUTO_PLAY_NTFY_PARAM

(No SET_STATUS.)

.. list-table::
   :header-rows: 1

   * - Type
     - Name
     - Function
     - Feature
   * - ``00``
     - SAR
     - ``0xB0``
     - Sound AR (spatial audio apps)
   * - ``01``
     - AUTO_PLAY
     - ``0xB1``
     - Auto Play
   * - ``02``
     - INTEGRATED_AUTO_PLAY
     - ``0xB8``
     - Auto Play inside Sound Connect
   * - ``10``
     - GATT_CONNECTABLE
     - ``0xB2``
     - allow a BLE GATT connection from partner apps
   * - ``20``
     - SAR_OPTIMIZATION_COMPASS_ACCEL_TYPE
     - ``0xB3``
     - head-tracking calibration, compass + accelerometer
   * - ``21``
     - SAR_OPTIMIZATION_ACCEL_TYPE
     - ``0xB6``
     - head-tracking calibration, accelerometer only

::

   GET:  B0 | 00|01|02|10
   RET:  B1 | 00 | n | n × SARService
   RET:  B1 | 01 | n | n × AutoPlayService
   RET:  B1 | 02 | autoPlayUniqueId u16                     (4 bytes)
   RET:  B1 | 10 | n | n × ExclusiveFunction

   GET:  B2 | 10|20|21
   RET/NTFY: B3|B5 | 10 | ED                                (3 bytes)
   RET/NTFY: B3|B5 | 20|21 | ED | calibrationValue          (4 bytes)

   GET:  B6 | 10            RET: B7 | 10 | OO
   SET:  B8 | 10 | OO
   NTFY: B9 | 10 | OO
   SET:  B8 | 20|21 | calibrationState
   NTFY: B9 | 20|21 | calibrationState

.. list-table::
   :header-rows: 1

   * - Enum
     - Values
   * - SARService
     - ``00`` LOCA_APP (Locatone), ``01`` SSCP (Microsoft Soundscape)
   * - AutoPlayService
     - ``00`` MS, ``01`` SPTF (Spotify), ``02`` EDL (Endel)
   * - ExclusiveFunction
     - ``00`` FW_UPDATE (GATT connection is unavailable during a firmware update)
   * - CalibrationValue
     - ``00`` UNOPTIMIZED, ``01`` OPTIMIZED
   * - CalibrationState
     - ``00`` ACCEL_MEASURING_START, ``01`` ACCEL_MEASURING_FAIL, ``02`` ACCEL_MEASURING_SUCCESS,
       ``03`` COMPASS_MEASURING_START, ``04`` COMPASS_MEASURING_FAIL, ``05``
       COMPASS_MEASURING_SUCCESS, ``06`` MEASURING_FINISH, ``07`` MEASURING_INTERRUPTED, ``08``
       ACCEL_FAIL_L_R_ARE_REVERSED, ``09`` ACCEL_FAIL_SWING_ANGLE_INSUFFICIENT, ``0A``
       ACCEL_FAIL_KEEP_TIME_OF_PEEK_OF_SWING_INSUFFICIENT, ``0B`` INTERRUPTED_DISCONNECT_L, ``0C``
       INTERRUPTED_DISCONNECT_R

- Service names: LOCA_APP is the Locatone app (``LocaApp_*`` strings); SPTF is Spotify
  (``AplayApp_Introduction_Sptfy``, package ``com.spotify.music``); EDL is Endel
  (``AplayApp_Introduction_Edl``, ``EdlApp_Setting_Description``, ``com.endel.endel``). SSCP is
  Soundscape: Sony's LinkBuds launch release names Microsoft Soundscape as the head-tracked
  spatial-audio app integrated with LinkBuds
  (`Sony, 2022-02-15 <https://sony.mediaroom.com/2022-02-15-Sony-Electronics-Introduces-LinkBuds,-a-New-Frontier-for-Headphones>`__).
  MS is not spelled out in the app, its resources or that release.

- The app never reads either list: the SAR and Auto Play lists are only stored. No app behaviour
  depends on these bytes.

.. _other-groups-safelistening-v2-table-2:

SAFE_LISTENING (v2 table 2)
---------------------------

.. list-table::
   :header-rows: 1

   * - Opcode
     - Name
   * - ``0x50``
     - SAFE_LISTENING_GET_CAPABILITY
   * - ``0x51``
     - SAFE_LISTENING_RET_CAPABILITY
   * - ``0x52``
     - SAFE_LISTENING_GET_STATUS
   * - ``0x53``
     - SAFE_LISTENING_RET_STATUS
   * - ``0x54``
     - SAFE_LISTENING_SET_STATUS
   * - ``0x55``
     - SAFE_LISTENING_NTFY_STATUS
   * - ``0x56``
     - SAFE_LISTENING_GET_PARAM
   * - ``0x57``
     - SAFE_LISTENING_RET_PARAM
   * - ``0x58``
     - SAFE_LISTENING_SET_PARAM
   * - ``0x59``
     - SAFE_LISTENING_NTFY_PARAM
   * - ``0x5A``
     - SAFE_LISTENING_GET_EXTENDED_PARAM
   * - ``0x5B``
     - SAFE_LISTENING_RET_EXTENDED_PARAM

.. list-table::
   :header-rows: 1

   * - Type
     - Name
     - Function
     - Feature
   * - ``00``
     - SAFE_LISTENING_HBS_1
     - ``0x50``
     - sound-exposure logging, headband, 12-byte records
   * - ``01``
     - SAFE_LISTENING_TWS_1
     - ``0x51``
     - same, true wireless (L+R)
   * - ``02``
     - SAFE_LISTENING_HBS_2
     - ``0x52``
     - headband, 13-byte records
   * - ``03``
     - SAFE_LISTENING_TWS_2
     - ``0x53``
     - true wireless, 13-byte records
   * - ``04``
     - SAFE_VOLUME_CONTROL
     - ``0x54``
     - WHO-level volume limiting
   * - ``05``
     - max volume level limit (inferred)
     - ``0x55``
     - limit the maximum volume level

.. _other-groups-sound-exposure-logging-types-0003:

Sound-exposure logging (types ``00``–``03``)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

   GET:  50 | t       RET: 51 | t | roundBase u8 | timestampBase u32 | minimumInterval u8 | logCapacity u8   (9 bytes)
   GET:  56 | t       RET: 57 | t | ED
   SET:  58 | t | logging OO | preview OO
   NTFY: 59 | t | logging OO | preview OO
   GET:  5A | t       RET: 5B | t | currentLevel u8 (dB, FF = invalid) | errorCause

   GET:  52 | t
   RET:  53 | 00|02 | logStatus | record                                  (15 / 16 bytes)
   RET:  53 | 01|03 | logStatusL | logStatusR | recordL | recordR         (28 / 30 bytes)
   NTFY: 55 | 00|02 | logStatus | n | n × record
   NTFY: 55 | 01|03 | logStatusL | logStatusR | n | n × record
   SET:  54 | 00|02 | logStatus | sync                                    (9 bytes)
   SET:  54 | 01|03 | logStatusL | logStatusR | syncL | syncR             (16 bytes)

**record** (12 bytes for types ``00``/``01``, 13 for ``02``/``03``), field names as used by the
app:

.. list-table::
   :header-rows: 1

   * - Offset
     - Size
     - Field
   * - 0
     - 1
     - target
   * - 1
     - 4
     - timeStamp
   * - 5
     - 2
     - rtcResetCounter
   * - 7
     - 1
     - accumulatedViewTime
   * - 8
     - 4
     - accumulatedSoundPressure
   * - 12
     - 1
     - ambientTime (13-byte records only)

**sync** (6 bytes): ``timestamp u32 | rtcRc u16``: the raw ``timeStamp`` and ``rtcResetCounter`` of
the newest record the app already has for that target, or zeros if it has none. The app sends it
with ``SENDING`` to request newer records, and with zeros and ``NOT_SENDING`` to stop.

Units (app computations):

.. list-table::
   :header-rows: 1

   * - Field
     - Unit
   * - roundBase
     - minutes (one record's time window)
   * - minimumInterval
     - seconds between ``5A`` current-level polls
   * - logCapacity
     - days
   * - timeStamp
     - seconds
   * - accumulatedViewTime
     - minutes
   * - accumulatedSoundPressure
     - 10⁻⁵ Pa²·s
   * - timestampBase
     - (stored, never used)

Mean level = 10·log10((P / 60) / t / (20 µPa)²), with P the accumulated sound pressure in Pa²·s
(``accumulatedSoundPressure`` is 10⁻⁵ Pa²·s, so P = value / 10⁵) and t the ``accumulatedViewTime``
in minutes. The WHO weekly allowance is 1.6 Pa²·h (NORMAL) or 0.51 Pa²·h (SENSITIVE).

- SET_PARAM patterns: on = ``00 01``, preview = ``01 00``, off = both ``01``.

- ``currentLevel`` is shown as the current dB in the Safe Listening screens.

.. list-table::
   :header-rows: 1

   * - Enum
     - Values
   * - SafeListeningTargetType
     - ``00`` HBS, ``01`` TWS_L, ``02`` TWS_R
   * - SafeListeningLogDataStatus
     - ``00`` DISCONNECTED, ``01`` SENDING, ``02`` COMPLETED, ``03`` NOT_SENDING, ``04`` ERROR
   * - SafeListeningErrorCause
     - ``00`` NOT_PLAYING, ``01`` IN_CALL, ``02`` DETACHED

.. _other-groups-safe-volume-control-type-04-app-jte-safevolumecontrolstatemachine:

Safe volume control (type ``04``)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

   SET:  54 | 04 | whoLevel           NTFY: 55 | 04 | whoLevel          (3 bytes)
   SET:  58 | 04 | OO | OO            NTFY: 59 | 04 | OO | OO           (4 bytes)

**WHO standard level**: ``00`` NORMAL, ``01`` SENSITIVE.

**Flags** (``OO`` each):

.. list-table::
   :header-rows: 1

   * - State
     - Bytes
   * - OFF_INACTIVE (feature off)
     - ``01 01``
   * - ON_INACTIVE (on, exposure under 80 %)
     - ``01 00``
   * - ON_ACTIVE (on, 7-day exposure at or over 80 % of the WHO allowance)
     - ``00 00``

The first flag is "limiting active", the second "feature on". The feature moves to ON_ACTIVE when
the 7-day exposure state is OVER_80, OVER_100 or CONTINUOUS_100.

.. _other-groups-max-volume-level-limit-type-05:

Max volume level limit (type ``05``)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

   GET:  50 | 05      RET: 51 | 05 | limitPattern | minimumInterval u8      (4 bytes)
   GET:  52 | 05      RET/NTFY: 53|55 | 05 | OO
   SET:  54 | 05 | OO
   GET:  56 | 05      RET/NTFY: 57|59 | 05 | idxOfMaxVolLv u8 (0–4)
   SET:  58 | 05 | idxOfMaxVolLv

**limitPattern**: ``00`` CLOSED_MDR, ``01`` OPEN_AIR_MDR.

.. _other-groups-party-v2-table-2-speakers:

PARTY (v2 table 2, speakers)
----------------------------

.. list-table::
   :header-rows: 1

   * - Opcode
     - Name
   * - ``0x70``
     - PARTY_GET_CAPABILITY
   * - ``0x71``
     - PARTY_RET_CAPABILITY
   * - ``0x72``
     - PARTY_GET_STATUS
   * - ``0x73``
     - PARTY_RET_STATUS
   * - ``0x74``
     - PARTY_SET_STATUS
   * - ``0x75``
     - PARTY_NTFY_STATUS
   * - ``0x76``
     - PARTY_GET_PARAM
   * - ``0x77``
     - PARTY_RET_PARAM
   * - ``0x78``
     - PARTY_SET_PARAM
   * - ``0x79``
     - PARTY_NTFY_PARAM
   * - ``0x7C``
     - PARTY_SET_EXTENDED_PARAM
   * - ``0x7D``
     - PARTY_NTFY_EXTENDED_PARAM

.. list-table::
   :header-rows: 1

   * - Type
     - Name
     - Function
   * - ``00``
     - DJ_CONTROL
     - ``0x70``
   * - ``01``
     - ILLUMINATION
     - ``0x71``
   * - ``02``
     - KARAOKE
     - ``0x72``
   * - ``03``
     - DJ_CONTROL_WITH_STATUS_DISABLE_REASON
     - ``0x73``
   * - ``04``
     - KARAOKE_WITH_STATUS_DISABLE_REASON
     - ``0x74``
   * - ``05``
     - LIVE_KARAOKE
     - ``0x75``
   * - ``06``
     - Auracast receiver (status, current stream)
     - ``0x76``
   * - ``07``
     - Auracast scanning
     - ``0x76``
   * - ``08``
     - Auracast reception
     - ``0x76``
   * - ``09``
     - Auracast receiver assistant, can't be used with Classic-only
     - ``0x77``

Types ``00``–``05`` are confirmed; ``06``–``09`` are inferred.

.. _other-groups-dj-control-00-03:

DJ control (``00``, ``03``)
~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

   GET:  70 | t       RET: 71 | t | n | n × DjEffect | numCustomEqBand u8 | customEqBandStep u8
   GET:  72 | t       RET/NTFY: 73|75 | 00 | status ED | customEqStatus ED
                      RET/NTFY: 73|75 | 03 | status ED | customEqStatus ED | n | n × disableReason
   GET:  76 | t       RET/NTFY: 77|79 | t | DjEffect | n | n × customEqBand u8
   SET:  78 | t | DjEffect | n | n × customEqBand u8
   SET:  7C | t | touchPadOp | x i8 | y i8                     (5 bytes; x, y −100…100)

.. _other-groups-illumination-01-u10b:

Illumination (``01``)
~~~~~~~~~~~~~~~~~~~~~

::

   GET:  70 | 01      RET: 71 | 01 | n | n × (IlluminationItem | ColorElement | PalettePattern)
   GET:  72 | 01      RET/NTFY: 73|75 | 01 | ED
   GET:  76 | 01      RET/NTFY: 77|79 | 01 | IlluminationItem (not RESET)
   SET:  78 | 01 | IlluminationItem
   SET:  7C | 01 | touchPadOp | x i8 | y i8 | r | g | b         (8 bytes)

.. _other-groups-karaoke-02-04-05-w10a:

Karaoke (``02``, ``04``, ``05``)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

   GET:  70 | t       RET: 71 | t | n | n × KaraokeItem | m | m × SamplerItem
   GET:  72 | t       RET/NTFY: 73|75 | 02 | ED | micPlugged | scoring                              (5 bytes)
                      RET/NTFY: 73|75 | 04 | itemsSamplersStatus | micPlugged | scoring | n | n × disableReason
   SET:  74 | 02|04 | scoring
   GET:  76 | t       RET/NTFY: 77|79 | t | n | n × value i8 | score u8
   SET:  78 | t | n | n × value i8
   SET:  7C | t | SamplerItem                                                                     (play sampler)
   GET:  76 | 05      RET/NTFY/SET: 77|79|78 | 05 | OO                                             (live karaoke)

- The param values are one byte per KaraokeItem, in capability order. Sliders send their position
  as a step index: echo ``0``–``3``, key ``0``–``12``, bass and treble ``0``–``10``. Key ``6`` is
  natural; the app labels a key value as (value − 6) flat/sharp, so one step is one semitone. Echo,
  bass and treble are shown without a unit. Vocal and voice changer use the enums below.

- DJ custom-EQ band values (``78``/``77``/``79 | t | DjEffect | n | …``) are never computed by the
  app: it echoes back the values the speaker reported, and custom EQ is edited with the touch pad
  (``7C``). ``customEqBandStep`` is stored and not used by the UI.

- ``score`` is 0–99, or ``FF`` for none; used as the karaoke score.

.. _other-groups-auracast-receiver-0609:

Auracast receiver (``06``–``09``)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

   GET:  72 | 06      RET/NTFY: 73|75 | 06 | ED | assistDisableReason                           (4 bytes)
   GET:  72 | 09      RET: 73 | 09 | ED | assistDisableReason
   GET:  76 | 06      RET/NTFY: 77|79 | 06 | receivingStatus | id[15] | passwordProtected | name str | programInfo str
   SET:  78 | 07 | scanningOperation
   NTFY: 79 | 07 | scanningStatus
   NTFY: 7D | 07 | id[15] | passwordProtected | name str | programInfo str                    (one found broadcast)
   SET:  78 | 08 | receptionOperation | id[15] | password str
   NTFY: 79 | 08 | receptionResult | id[15]                                                   (18 bytes)

``id`` is 15 opaque bytes (``id0``–``id14``) identifying the broadcast; strings here are up to 255
bytes.

.. _other-groups-party-enums:

PARTY enums
~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Enum
     - Values
   * - DjEffect
     - ``00`` DJ_OFF, ``01`` ISOLATOR, ``02`` FLANGER, ``03`` SAMPLER_DRUMS, ``04``
       SAMPLER_AUDIENCE, ``05`` SAMPLER_PHASER, ``06`` SAMPLER_RHYZM, ``07`` SAMPLER_SCRATCH,
       ``08`` SAMPLER_VOICE, ``09`` SAMPLER_REGGAEHORN, ``0A`` SAMPLER_ROBOT, ``0B`` CUSTOM_EQ,
       ``0C`` SAMPLER_DRUM_ROLL, ``0D`` SAMPLER_EXPLOSION, ``0E`` SAMPLER_CLAP, ``0F``
       SAMPLER_DRUMS_7_SOUNDS
   * - TouchPadOperation
     - ``00`` DOWN_CONTROL_START, ``01`` UP_CONTROL_STOP, ``02`` MOVE
   * - StatusDisableReason
     - ``00`` TV_SOUND_BOOSTER, ``01`` DEMO_MODE, ``02`` SPEAKING
   * - IlluminationItem
     - ``00`` RESET, ``01`` PARTY_FLASH, ``02`` CUSTOM_COLOR
   * - ColorElement
     - ``00`` RGB_FULL_COLOR
   * - PalettePattern
     - ``00`` selectable from all directions, ``01`` colour horizontally / parameter vertically
   * - KaraokeItem
     - ``00`` ECHO (4 steps), ``01`` KEY (13 steps), ``02`` VOCAL fader/guide, ``03``
       VOICE_CHANGER, ``04`` SAMPLER, ``05`` SCORING, ``06`` BASS (11 steps), ``07`` TREBLE (11
       steps)
   * - VocalSetting
     - ``00`` FADER_OFF, ``01`` GUIDE_VOCAL, ``02`` FADER_ON
   * - VoiceChangerItem
     - ``00`` OFF, ``01`` DOUBLE_TRACKING, ``02`` MUNCHKIN, ``03`` MOUSE, ``04`` RADIO
   * - SamplerItem
     - ``00`` KARAOKE_HANDCLAP, ``01`` VOICE_LETS_GO, ``02`` REGGAEHORN, ``03`` VOICE_COME_ON
   * - MicPluggedStatus
     - ``00`` PLUG_IN, ``01`` UNPLUG
   * - ScoringStatus
     - ``00`` STOP, ``01`` START, ``02`` WAIT
   * - KaraokeItemsSamplersStatus
     - ``00`` ENABLE, ``01`` DISABLE, ``02`` ENABLE_EXCEPT_TO_VOICE
   * - AuracastAssistDisableReason
     - ``00`` NO_REASON, ``01`` DURING_A_CALL, ``02`` DURING_PARTY_CHAIN, ``03`` DURING_STEREO_PAIR
   * - AuracastReceivingStatus
     - ``00`` NOT_RECEIVING, ``01`` RECEIVING
   * - AuracastPasswordProtected
     - ``00`` UNKNOWN, ``01`` NOT_PROTECTED, ``02`` PASSWORD_PROTECTED
   * - AuracastScanningOperation
     - ``00`` START_SCANNING, ``01`` STOP_SCANNING
   * - AuracastScanningStatus
     - ``00`` STARTED, ``01`` STOPPED, ``02`` TIMED_OUT, ``03`` STOPPED_DUE_TO_RECEPTION_REQUEST,
       ``04`` STOPPED_DUE_TO_EXCLUSIVE_STATE, ``05`` STOPPED_DUE_TO_TEMPORARY_CONDITION
   * - AuracastReceptionOperation
     - ``00`` START_RECEIVING, ``01`` STOP_RECEIVING
   * - AuracastReceptionOperationResult
     - ``00`` RECEPTION_STARTED_SUCCESSFULLY, ``01`` PASSWORD_REQUIRED, ``02`` INCORRECT_PASSWORD,
       ``03`` SPECIFIED_ID_NOT_FOUND, ``04`` RECEPTION_STOPPED

.. _other-groups-hardware-verification:

Hardware verification
---------------------

These depend only on firmware; the app neither sends nor interprets the bytes involved. Table-1
payloads go in ``DATA_MDR``, table-2 in ``DATA_MDR_NO2`` (:ref:`transport.md <transport-frame>`).

.. list-table::
   :header-rows: 1

   * - #
     - What to verify
     - Send
     - Outcome → meaning
   * - 1
     - LOG ``C9 02`` (sound dropout) bytes 2–3 and payload
     - nothing; on a device announcing function ``0xC3``, capture ``C9 02`` frames during forced
       dropouts (walk out of range)
     - Correlate bytes 2–3 and the payload with dropout count/duration.
   * - 2
     - Whether logs can be turned off
     - ``C4 00 01``, ``C4 01 01``
     - ACK and no more ``C9 00``/``C9 01`` → disable works. Error or logs continue → enable-only.
   * - 3
     - LEA EXTENDED_PARAM layouts
     - ``4A F5`` … ``4A FF`` (table 1) on an LE Audio device
     - A ``4B`` reply → record its layout per type. No reply → unused.
   * - 4
     - Inquired type for function ``0x6E``
     - ``62 FD``, ``66 FD`` (table 2) on a device announcing ``0x6E``
     - ``63 FD …``/``67 FD …`` → type is ``FD``. Otherwise try ``60 6E``.
   * - 5
     - Safe Listening ``timestampBase``
     - ``50 00`` (or ``50 01``), then ``52 00``
     - Compare ``timestampBase`` with record ``timeStamp`` values and the phone clock to find its
       epoch/unit.
   * - 6
     - DJ custom-EQ band and karaoke echo/bass/treble physical units
     - ``78 00 0B n <n band values>`` (DJ custom EQ; n = numCustomEqBand from ``71 00``),
       ``78 02 n <n values>`` (karaoke), stepping one value at a time
     - Measure output level per step (dB) or echo amount.
