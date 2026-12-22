.. _power-and-common-power-and-common-groups:

Power and COMMON groups
=======================

Unverified against hardware; read from Sound Connect 13.4.0. Framing, data types and the inverted
``EnableDisable`` / ``OnOffSettingValue`` enums are in ``docs/transport.md``. ``CONNECT_*``
(protocol info, support functions, device info) is documented elsewhere.

Notation: payload bytes, ``|`` between fields, hex. Every payload starts
``opcode | inquired type``. "Exact" = the app rejects any other length.

.. _power-and-common-opcode-map:

Opcode map
----------

.. list-table::
   :header-rows: 1

   * - Generation / table
     - Group
     - Opcodes
   * - v1 table 1 (``DATA_MDR`` ``0x0C``)
     - COMMON
     - ``10``/``11``/``13`` BATTERY_LEVEL get/ret/ntfy, ``14``/``15``/``17`` UPSCALING_EFFECT,
       ``18``/``19``/``1B`` AUDIO_CODEC, ``1C``/``1D`` BLUETOOTH_DEVICE_INFO, ``22`` SET_POWER_OFF,
       ``24``/``25``/``27`` CONNECTION_STATUS, ``28``/``29`` CONCIERGE_DATA, ``2E``/``2F``
       SET/NTFY_LINK_CONTROL
   * - v1 table 1
     - SYSTEM (power types only)
     - ``F0``..``F9`` with types ``02`` POWER_SAVING_MODE, ``04`` AUTO_POWER_OFF
   * - v2 table 1 (``0x0C``)
     - COMMON
     - ``10`` GET_CAPABILITY, ``11`` RET_CAPABILITY, ``12`` GET_STATUS, ``13`` RET_STATUS, ``15``
       NTFY_STATUS, ``18`` SET_PARAM, ``19`` NTFY_PARAM (no ``14``, ``16``, ``17``)
   * - v2 table 1
     - POWER
     - ``20``/``21`` GET/RET_CAPABILITY, ``22``/``23``/``24``/``25`` GET/RET/SET/NTFY_STATUS,
       ``26``/``27``/``28``/``29`` GET/RET/SET/NTFY_PARAM
   * - v2 table 2 (``DATA_MDR_NO2`` ``0x0E``)
     - POWER
     - same opcodes ``20``..``29``

.. _power-and-common-shared-enums:

Shared enums
------------

.. list-table::
   :header-rows: 1

   * - Enum
     - Values
   * - v1 ``BatteryChargingStatus``
     - ``00`` NOT_CHARGING, ``01`` CHARGING, ``F0`` UNKNOWN
   * - v2 ``BatteryChargingStatus``
     - ``00`` NOT_CHARGING, ``01`` CHARGING, ``02`` UNKNOWN, ``03`` CHARGED
   * - ``CommonStatus``, v2 ``EnableDisable``
     - ``00`` ENABLE, ``01`` DISABLE
   * - v2 ``OnOffSettingValue``
     - ``00`` ON, ``01`` OFF
   * - v1 ``PowerSavingModeSettingValue``
     - ``00`` OFF, ``01`` ON (not inverted)
   * - v2 ``RequestResult``
     - ``00`` ACCEPTED, ``01`` DECLINED
   * - v1 ``ConnectionStatus``, v2 ``CommonConnectionStatus``
     - ``00`` NOT_CONNECTED, ``01`` CONNECTED
   * - ``AudioCodec``
     - ``00`` UNSETTLED, ``01`` SBC, ``02`` AAC, ``10`` LDAC, ``20`` APT_X, ``21`` APT_X_HD, ``30``
       LC3 (v2 only), ``FF`` OTHER
   * - ``UpscalingEffectType``
     - ``00`` DSEE_HX, ``01`` DSEE, ``02`` DSEE_HX_AI, ``03`` DSEE_ULTIMATE (v2 only)
   * - ``UpscalingEffectStatus``
     - ``00`` OFF, ``01`` VALID, ``02`` INVALID
   * - ``DeviceSpecialMode`` (v2)
     - ``00`` NORMAL, ``01`` TWO_DEVICES_CONNECTION_MODE, ``02`` STEREO_PAIR, ``03`` USB_DONGLE,
       ``04`` PARTY_CONNECT, ``05`` PARTY_CHAIN_TRANSMITTER, ``06`` PARTY_CHAIN_RECEIVER, ``07``
       AURACAST_TRANSMITTER, ``08`` AURACAST_RECEIVER
   * - ``ConnectionEstablishedTimeStatus``
     - ``00`` VALID, ``01`` INVALID
   * - ``RequestType`` (v2 common)
     - ``00`` UNDER_CONFIRMATION, ``01`` EXECUTE
   * - v1 ``ProtocolAutoPowerOffElementId``
     - ``00`` 5 min, ``01`` 30 min, ``02`` 60 min, ``03`` 180 min, ``10`` when removed from ears,
       ``11`` disabled
   * - v2 ``ProtocolAutoPowerOffElement`` (type ``04``)
     - ``00`` 5 min, ``01`` 30 min, ``02`` 60 min, ``03`` 180 min, ``04`` 15 min, ``11`` disabled
   * - v2 ``ProtocolAutoPowerOffWearingDetectionElement`` (type ``05``)
     - as above plus ``10`` when removed from ears
   * - ``ProtocolPowerExclusiveFunction``
     - ``00`` SOUND_EFFECT, ``01`` LIGHTING_MODE
   * - ``BatterySafeModeEffectStatusControl``
     - ``00`` NOT_TO_CHANGE, ``01`` TURN_OFF_THE_EFFECT
   * - ``AutoStandbyCandidateElement`` (T2)
     - ``00`` AUTO_STANDBY_IN_15_MIN
   * - ``NoticeForBatteryNecessity`` (T2)
     - ``00`` NECESSARY, ``01`` UNNECESSARY
   * - ``MonitoringCapability`` (T2)
     - ``00`` MONITOR_DURING_NOT_CHARGING, ``01`` MONITOR_DURING_CASE_IN
   * - ``UsbSubmersionStatus`` (T2)
     - ``00`` USB_IS_SUBMERGED, ``01`` USB_IS_NOT_SUBMERGED
   * - ``ProtocolUsbOverheatDetectionStatus`` (T2)
     - ``00`` OVERHEATING, ``01`` NOT_OVERHEATING

``FF`` (and v2 ``AudioCodec`` ``FE``) is ``OUT_OF_RANGE``, the app's "invalid" sentinel; the app
rejects it.

.. _power-and-common-v1-common-table-1:

v1 COMMON (table 1)
-------------------

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Get battery
     - ``10`` | type
     -
   * - Ret / ntfy battery, type ``00`` BATTERY or ``02`` CRADLE_BATTERY
     - ``11``/``13`` | type | level | charging
     -
   * - Ret / ntfy battery, type ``01`` LEFT_RIGHT_BATTERY
     - ``11``/``13`` | ``01`` | L level | L charging | R level | R charging
     -
   * - Get upscaling effect
     - ``14`` | ``00``
     -
   * - Ret / ntfy upscaling effect
     - ``15``/``17`` | ``00`` | UpscalingEffectType | UpscalingEffectStatus
     -
   * - Get audio codec
     - ``18`` | ``00``
     -
   * - Ret / ntfy audio codec
     - ``19``/``1B`` | ``00`` | AudioCodec
     -
   * - Get Bluetooth device info
     - ``1C`` | info type
     -
   * - Ret Bluetooth device info
     - ``1D`` | info type | len (u8) | UTF-8 string (len ≤ 128)
     -
   * - Power off
     - ``22`` | ``00`` | ``01`` USER_POWER_OFF
     - ``PowerOffSettingValue`` (``00`` NO_USE, ``01`` USER_POWER_OFF)
   * - Get L/R connection status
     - ``24`` | ``01``
     -
   * - Ret / ntfy L/R connection status
     - ``25``/``27`` | ``01`` | left ConnectionStatus | right ConnectionStatus
     -
   * - Get concierge data
     - ``28`` | ``00`` [| ASCII, ≤ 64 bytes]
     - the app sends no string
   * - Ret concierge data
     - ``29`` | ``00`` | string (rest of payload, ≤ 1024)
     -
   * - Set link control (keep alive)
     - ``2E`` | ``00`` KEEP_ALIVE | CommonStatus | minutes (u8)
     -
   * - Ntfy link control
     - ``2F`` | ``00`` | CommonStatus
     -

Inquired types: ``BatteryInquiredType`` ``00``/``01``/``02``; ``ConnectionStatusInquiredType``
``01`` LEFT_RIGHT_CONNECTION_STATUS (no ``00``); ``CommonCapabilityInquiredType`` and
``PowerOffInquiredType`` ``00`` FIXED_VALUE; ``LinkControlInquiredType`` ``00`` KEEP_ALIVE;
``BluetoothDeviceInfoType`` ``00`` BLUETOOTH_DEVICE_ADDRESS (string must parse as a BD address),
``01`` BLE_HASH_VALUE. Level is a u8 percentage.

Battery reads send GET and wait for ``11``, then observe ``13``. Concierge data and keep alive are
described below.

.. _power-and-common-concierge-data:

Concierge data
~~~~~~~~~~~~~~

The concierge string (v1 ``29 00 …``, v2 ``13 00 …``) is a **JSON object**, opaque to the app
except for an optional ``network`` member. It is fetched only when the user opens Help from the
dashboard and the device lists support function CONCIERGE_DATA (v1 ``0x22``, v2 ``0x10``). The app
parses it as a JSON object, masks ``network.ipAddr``, ``subnetMask``, ``primaryDns``,
``secondaryDns``, ``defaultGateway``, their ``…Ipv6`` forms, ``linkLocalAddrIpv6`` and ``ssid``, and
sends the result as the ``json`` property of the target device in the Sony support (concierge)
request. Without the support function no concierge data is available.

.. _power-and-common-keep-alive-eco-timer:

Keep alive ("eco timer")
~~~~~~~~~~~~~~~~~~~~~~~~

The app sends ``2E 00 00 <min>`` (ENABLE) and ``2E 00 01 00`` (DISABLE). The app only ever passes
5. While the relevant screens are open it asks the headset not to power itself off. The v2
equivalent is POWER type ``07`` below. The app parses a ``2F 00`` notification but does not wait for
it; whether v1 firmware sends ``2F`` is under
:ref:`Hardware verification <power-and-common-hardware-verification>`.

.. _power-and-common-v1-system-power-saving-mode-and-auto-power-off:

v1 SYSTEM: power saving mode and auto power off
-----------------------------------------------

Other SYSTEM types belong to other documents.

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Get capability
     - ``F0`` | ``02``
   * - Ret capability, power saving
     - ``F1`` | ``02`` | setting type (``00`` ON_OFF)
   * - Get status / param
     - ``F2`` / ``F6`` | ``02``
   * - Ret / ntfy status, power saving
     - ``F3``/``F5`` | ``02`` | CommonStatus
   * - Ret / ntfy / set param, power saving
     - ``F7``/``F9``/``F8`` | ``02`` | ``00`` ON_OFF | value (``00`` OFF, ``01`` ON)
   * - Get capability / status / param, auto power off
     - ``F0``/``F2``/``F6`` | ``04``
   * - Ret capability, auto power off
     - ``F1`` | ``04`` | N | N × ElementId
   * - Ret / ntfy status, auto power off
     - ``F3``/``F5`` | ``04`` | ProtocolStatus
   * - Ret / ntfy / set param, auto power off
     - ``F7``/``F9``/``F8`` | ``04`` | ``01`` ACTIVE_AND_SELECT_TIME_ID | active ElementId |
       last-selected ElementId

Auto power off reads: GET status → ``F3``, GET param → ``F7``, observe ``F5``/``F9``. "Active" is
the element in effect (including "disabled" and "when removed from ears"); "last selected" is the
time the user last chose, retained so the UI can restore it.

.. _power-and-common-v2-common-table-1-commoninquiredtype:

v2 COMMON (table 1, ``CommonInquiredType``)
-------------------------------------------

.. list-table::
   :header-rows: 1

   * - Type
     - Name
     - GET_CAP / RET_CAP
     - GET / RET / NTFY_STATUS
     - SET / NTFY_PARAM
   * - ``00``
     - CONCIERGE
     - —
     - ``12`` / ``13``
     - —
   * - ``01``
     - CONNECTION_STATUS
     - —
     - ``12`` / ``13`` / ``15``
     - —
   * - ``02``
     - AUDIO_CODEC
     - —
     - ``12`` / ``13`` / ``15``
     - —
   * - ``03``
     - UPSCALING_EFFECT
     - —
     - ``12`` / ``13`` / ``15``
     - —
   * - ``04``
     - BLE_SETUP
     - ``10`` / ``11``
     - —
     - —
   * - ``05``
     - CONNECTION_ESTABLISHED_TIME
     - —
     - —
     - ``18`` / ``19``
   * - ``06``
     - DEVICE_SPECIAL_MODE
     - —
     - ``12`` / ``13`` / ``15``
     - —
   * - ``07``
     - SMART_PHONE_AND_CONNECTED_DEVICE_INFORMATION
     - ``10`` / ``11``
     - —
     - —
   * - ``08``
     - TANDEM_RECONNECTION_REQUEST
     - —
     - —
     - ``19`` only
   * - ``09``
     - DISPLAY_FW_VERSION
     - ``10`` / ``11``
     - —
     - —
   * - ``0A``
     - DISCONNECT_GATT_REQUEST
     - —
     - —
     - ``19`` only

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Get capability
     - ``10`` | type (``04``, ``07``, ``09``)
   * - Ret capability BLE_SETUP
     - ``11`` | ``04`` | BD address (17 ASCII, ``XX:XX:XX:XX:XX:XX``) | BLE hash value (8 ASCII)
   * - Ret capability SMART_PHONE_AND_CONNECTED_DEVICE_INFORMATION
     - ``11`` | ``07`` | smartphone BD address (17 ASCII) | connected-device BD address (17 ASCII)
   * - Ret capability DISPLAY_FW_VERSION
     - ``11`` | ``09`` | len (u8, ≤ 128) | UTF-8 version string
   * - Get status
     - ``12`` | type (``00``, ``01``, ``02``, ``03``, ``06``)
   * - Ret status CONCIERGE
     - ``13`` | ``00`` | UTF-8 string (rest, ≥ 1 byte)
   * - Ret / ntfy status CONNECTION_STATUS
     - ``13``/``15`` | ``01`` | left | right (CommonConnectionStatus)
   * - Ret / ntfy status AUDIO_CODEC
     - ``13``/``15`` | ``02`` | AudioCodec
   * - Ret / ntfy status UPSCALING_EFFECT
     - ``13``/``15`` | ``03`` | UpscalingEffectType | UpscalingEffectStatus
   * - Ret / ntfy status DEVICE_SPECIAL_MODE
     - ``13``/``15`` | ``06`` | N | N × DeviceSpecialMode
   * - Set param CONNECTION_ESTABLISHED_TIME
     - ``18`` | ``05`` | status | Unix time (u64 BE, s) | UTC year (u16 BE) | month | day | hour |
       minute | second | TZ hours (i8) | TZ minutes (i8)
   * - Ntfy param CONNECTION_ESTABLISHED_TIME
     - ``19`` | ``05``
   * - Ntfy param TANDEM_RECONNECTION_REQUEST
     - ``19`` | ``08`` | RequestType | BD address (17 ASCII)
   * - Ntfy param DISCONNECT_GATT_REQUEST
     - ``19`` | ``0A``

Notes:

- Connection established time: the app sends ``18 05 …`` with status VALID and waits for ``19 05``.
  Month is 1–12; the time zone is the raw UTC offset in minutes, split into ``/ 60`` and ``% 60``,
  so DST is not included and both parts are negative west of UTC.

- Disconnect GATT request: the app only observes ``19 0A``; the headset asks the app to drop its BLE
  GATT link.

- Tandem reconnection request: the app stores the request and acts on it only when support function
  TANDEM_RECONNECTION_REQUEST ``0x1A`` is listed:

.. list-table::
   :header-rows: 1

   * - RequestType
     - App action
   * - ``00`` UNDER_CONFIRMATION
     - shows the "connecting" dialog
   * - ``01`` EXECUTE
     - disconnects every Tandem link, then reconnects the same device over the same transport (GATT
       if the current link is GATT, else SPP). The address argument is not used

- BLE setup / phone info / display FW version: the device capability stores the BD address, BLE hash
  and display FW version. For SMART_PHONE_AND_CONNECTED_DEVICE_INFORMATION, wire address 1 (bytes
  2–18) is labelled "Phone bd address" and wire address 2 (bytes 19–35) is labelled "Device bd
  address". The smartphone address is used as the phone ID by auto-switch and auto-play.

- Quirk: the RET_CAPABILITY check is ``(… opcode == 0x11 && (type == 04 || type == 07)) || type ==
  09``, so any payload whose second byte is ``09`` passes that check.

L/R connection reads: GET → ``13``, observe ``15``.

.. _power-and-common-v2-power-table-1-powerinquiredtype:

v2 POWER, table 1 (``PowerInquiredType``)
-----------------------------------------

.. list-table::
   :header-rows: 1

   * - Type
     - Name
     - Messages
   * - ``00``
     - BATTERY
     - status get/ret/ntfy
   * - ``01``
     - LEFT_RIGHT_BATTERY
     - status get/ret/ntfy
   * - ``02``
     - CRADLE_BATTERY
     - status get/ret/ntfy
   * - ``03``
     - POWER_OFF
     - SET_STATUS
   * - ``04``
     - AUTO_POWER_OFF
     - cap, status, param, set param
   * - ``05``
     - AUTO_POWER_OFF_WITH_WEARING_DETECTION
     - cap, status, param, set param
   * - ``06``
     - POWER_SAVE_MODE
     - status, param, set param
   * - ``07``
     - LINK_CONTROL (keep alive)
     - SET_STATUS, NTFY_STATUS
   * - ``08``
     - BATTERY_WITH_THRESHOLD
     - status get/ret/ntfy
   * - ``09``
     - LR_BATTERY_WITH_THRESHOLD
     - status get/ret/ntfy
   * - ``0A``
     - CRADLE_BATTERY_WITH_THRESHOLD
     - status get/ret/ntfy
   * - ``0B``
     - BATTERY_SAFE_MODE
     - cap, param, set param
   * - ``0C``
     - CARING_CHARGE
     - status, param, set param
   * - ``0D``
     - BT_STANDBY
     - status, param, set param
   * - ``0E``
     - STAMINA
     - cap, status, param, set param
   * - ``0F``
     - AUTOMATIC_TOUCH_PANEL_BACKLIGHT_TURN_OFF
     - status, param, set param

.. _power-and-common-batteries:

Batteries
~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Get status
     - ``22`` | type
   * - Ret / ntfy ``00``, ``02``
     - ``23``/``25`` | type | level (0–100) | charging
   * - Ret / ntfy ``08``, ``0A``
     - ``23``/``25`` | type | level | charging | threshold (0–100)
   * - Ret / ntfy ``01``
     - ``23``/``25`` | ``01`` | L level | L charging | R level | R charging
   * - Ret / ntfy ``09``
     - ``23``/``25`` | ``09`` | L level | L charging | R level | R charging | L threshold | R
       threshold

The app picks the ``*_WITH_THRESHOLD`` type when the device lists support function
``BATTERY_LEVEL_WITH_THRESHOLD`` (``0x28``), ``LR_…`` (``0x29``), ``CRADLE_…`` (``0x2A``), else the
plain one for ``BATTERY_LEVEL_INDICATOR`` (``0x20``), ``LEFT_RIGHT_…`` (``0x21``), ``CRADLE_…``
(``0x22``). Each read sends GET (``22``), waits for ``23`` of the same type, then observes ``25``.

Threshold is a battery percentage (0–100). The app interprets it only for the cradle, as "level
below threshold = low":

.. list-table::
   :header-rows: 1

   * - Type
     - What the app does with the threshold
   * - ``0A`` CRADLE_BATTERY_WITH_THRESHOLD
     - level < threshold; when true and the device lists ``0x2A``, the app posts the OS notification
       "The battery level of the %s charging case is low. Charging recommended."
   * - ``08`` BATTERY_WITH_THRESHOLD
     - stored but never read; the app also forces charging status to NOT_CHARGING
   * - ``09`` LR_BATTERY_WITH_THRESHOLD
     - stored per side, never read

What the headset itself does at its threshold is under
:ref:`Hardware verification <power-and-common-hardware-verification>`.

.. _power-and-common-power-off-and-keep-alive:

Power off and keep alive
~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Power off
     - ``24`` | ``03`` | ``01`` USER_POWER_OFF
   * - Keep alive on / off
     - ``24`` | ``07`` | EnableDisable | ``05``
   * - Keep alive state
     - ``25`` | ``07`` | EnableDisable

v2 ``PowerOffSettingValue`` also has ``FF`` FACTORY_POWER_OFF, which the app rejects. The app
only accepts 5 minutes and always writes ``05``.

.. _power-and-common-auto-power-off-04-05:

Auto power off (``04``, ``05``)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Get capability / status / param
     - ``20`` / ``22`` / ``26`` | type
   * - Ret capability
     - ``21`` | type | N | N × element
   * - Ret / ntfy status
     - ``23``/``25`` | type | EnableDisable
   * - Ret / ntfy / set param
     - ``27``/``29``/``28`` | type | current element | last-selected element

Element enum is ``ProtocolAutoPowerOffElement`` for ``04``,
``ProtocolAutoPowerOffWearingDetectionElement`` for ``05``. The app sends ``22 04`` / ``22 05`` and
observes ``25`` and ``29``. Support functions: AUTO_POWER_OFF ``0x24``,
AUTO_POWER_OFF_WITH_WEARING_DETECTION ``0x25``.

.. _power-and-common-onoff-settings-06-0c-0d-0e-0f:

On/off settings (``06``, ``0C``, ``0D``, ``0E``, ``0F``)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Get status / param
     - ``22`` / ``26`` | type
   * - Ret / ntfy status
     - ``23``/``25`` | type | EnableDisable
   * - Ret / ntfy / set param
     - ``27``/``29``/``28`` | type | OnOffSettingValue
   * - Stamina capability
     - ``20`` | ``0E`` → ``21`` | ``0E`` | N | N × ProtocolPowerExclusiveFunction

Status = whether the setting can be changed now; param = the setting. Support functions:
POWER_SAVING_MODE_ON_OFF ``0x26``, CARING_CHARGE ``0x2C``, BT_STANDBY ``0x2D``, STAMINA ``0x2E``,
AUTOMATIC_TOUCH_PANEL_BACKLIGHT_TURN_OFF ``0x2F``.

Stamina and BT standby are tied to the ALERT group: the stamina capability lists functions Stamina
switches off, and switching triggers fixed alerts ``82``
CAUTION_FOR_SETTINGS_STAMINA_FROM_ON_TO_OFF, ``83`` …_NO_LIGHTING_MODE, ``84`` …_FROM_OFF_TO_ON,
``85`` …_FROM_OFF_TO_ON_NO_LIGHTING_MODE (``reference/commands.json`` has all four, 130–133). BT
standby uses flexible alert ``0A``
CAUTION_FOR_FUNCTIONS_THAT_ARE_EXCLUSIVE_WITH_BT_STANDBY_OFF, which the app answers.

.. _power-and-common-battery-safe-mode-0b:

Battery safe mode (``0B``)
~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Get capability
     - ``20`` | ``0B``
   * - Ret capability
     - ``21`` | ``0B`` | battery threshold (0–100) | N1 | N1 × table-1 FunctionType | N2 | N2 ×
       table-2 FunctionType
   * - Get param
     - ``26`` | ``0B``
   * - Ret / ntfy param
     - ``27``/``29`` | ``0B`` | setting OnOff | effect active OnOff
   * - Set param
     - ``28`` | ``0B`` | setting OnOff | BatterySafeModeEffectStatusControl

The app sends ``28 0B <on/off> 00`` to change the setting and ``28 0B 00 01`` (ON,
TURN_OFF_THE_EFFECT) to stop an active effect. The threshold and both function lists are stored;
"effect active" greys out other settings. The UI name is "Auto Power Save"; the threshold is the
battery level at or below which power save mode starts and the function lists are the settings it
changes: the app shows "Reduces power consumption to extend headphone use time when the battery
level reaches %d%% or below. The settings for the following features will be automatically changed."
with ``%d`` the threshold. No status messages (GET_STATUS is rejected for ``0B``). Support function
BATTERY_SAFE_MODE ``0x2B``.

.. _power-and-common-v2-power-table-2-powerinquiredtype:

v2 POWER, table 2 (``PowerInquiredType``)
-----------------------------------------

.. list-table::
   :header-rows: 1

   * - Type
     - Name
     - Support function (table 2)
   * - ``00``
     - AUTO_STANDBY
     - ``0x20``
   * - ``01``
     - CARING_CHARGE_WITH_THRESHOLD
     - ``0x22``
   * - ``02``
     - USB_SUBMERSION
     - ``0x23``
   * - ``03``
     - USB_OVERHEAT_DETECTION
     - ``0x24``

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Get capability
     - ``20`` | type (``00``..``02``; ``03`` inferred)
   * - Ret capability ``00``
     - ``21`` | ``00`` | AutoStandbyCandidateElement (byte 2 must be ``00``; bytes after it are
       ignored)
   * - Ret capability ``01``
     - ``21`` | ``01`` | threshold (1–100)
   * - Ret capability ``02`` / ``03``
     - ``21`` | type | MonitoringCapability
   * - Get status
     - ``22`` | type
   * - Ret / ntfy status ``00``
     - ``23``/``25`` | ``00`` | EnableDisable
   * - Ret / ntfy status ``01``
     - ``23``/``25`` | ``01`` | EnableDisable | NoticeForBatteryNecessity
   * - Ret / ntfy status ``02``
     - ``23``/``25`` | ``02`` | UsbSubmersionStatus
   * - Ret / ntfy status ``03``
     - ``23``/``25`` | ``03`` | ProtocolUsbOverheatDetectionStatus
   * - Get param
     - ``26`` | ``00`` or ``01``
   * - Ret / ntfy / set param ``00``, ``01``
     - ``27``/``29``/``28`` | type | OnOffSettingValue
   * - Ntfy param ``02`` / ``03``
     - ``29`` | type | RequestResult (user confirmation)

For USB submersion the app treats ``29 02 00`` (ACCEPTED) as the user having confirmed on the device
and clears its warning state; DECLINED is only logged. The app never sends SET for ``02`` or ``03``.

- AUTO_STANDBY capability: the capability reads byte 2 as the element and rejects any value other
  than ``00``, so a ``count | list`` form (``21 00 01 00``) would fail validation (``01`` is
  OUT_OF_RANGE). The UI text is fixed: "…not in use for approx. 15 minutes, the device turns off
  automatically".

- USB_OVERHEAT_DETECTION (``03``) has its own enums ``ProtocolMonitoringCapability`` (same values as
  ``MonitoringCapability``), ``ProtocolUsbOverheatDetectionStatus`` and ``ProtocolRequestResult``.
  Its alerts are ``94``/``95`` CAUTION_FOR_USB_OVERHEAT_DETECTION_DURING_NOT_CHARGING / _CASE_IN;
  USB submersion uses ``91``/``92``. The two are independent support functions (``0x23``, ``0x24``)
  checked one after the other in the capability fetch (USB_OVERHEAT_DETECTION is ``20 03`` on table
  2), so a device can list both.

.. _power-and-common-version-differences:

Version differences
-------------------

.. list-table::
   :header-rows: 1

   * - Topic
     - v1
     - v2
   * - Battery
     - COMMON ``10``/``11``/``13``, charging UNKNOWN = ``F0``
     - POWER ``22``/``23``/``25``, adds CHARGED ``03``, UNKNOWN = ``02``, ``*_WITH_THRESHOLD``
       types
   * - L/R connection
     - COMMON ``24``/``25``/``27`` type ``01``
     - COMMON ``12``/``13``/``15`` type ``01``
   * - Codec, upscaling
     - dedicated COMMON opcodes, type ``00``
     - COMMON status types ``02``, ``03``; adds LC3 and DSEE_ULTIMATE
   * - Power off
     - ``22 00 01``
     - ``24 03 01``
   * - Keep alive
     - ``2E 00 <status> <minutes>``
     - ``24 07 <status> 05``
   * - Concierge
     - ``28``/``29`` type ``00``
     - ``12``/``13`` type ``00``
   * - BT address / BLE hash
     - ``1C``/``1D``, one string per request
     - ``10 04`` → both in one fixed 27-byte reply
   * - Power saving
     - SYSTEM type ``02``, ON = ``01``, extra setting-type byte
     - POWER type ``06``, ON = ``00``
   * - Auto power off
     - SYSTEM type ``04``, param has type byte ``01``
     - POWER types ``04``/``05``, adds 15 min; "removed from ears" only in ``05``
   * - Status enable flag
     - ``CommonStatus``
     - ``EnableDisable`` (same bytes)

.. _power-and-common-example:

Example
-------

v2 auto power off "30 min, last 30 min" (seq 0) and v2 power off (seq 1), checked with
``sony_mdr.encode``:

::

   28 04 01 01   ->  3E 0C 00 00 00 00 04 28 04 01 01 3D 2E 3C   (checksum 3E, escaped)
   24 03 01      ->  3E 0C 01 00 00 00 03 24 03 01 38 3C

.. _power-and-common-hardware-verification:

Hardware verification
---------------------

Only firmware behaviour is left; the layouts above are fixed. Frames are seq 0, built with
``sony_mdr.encode`` (framing in :doc:`transport.md <transport>`).

.. list-table::
   :header-rows: 1

   * - What to verify
     - Send (payload → frame)
     - Outcome → meaning
   * - v1 keep alive: ``2F`` confirmation of ``2E`` (v1 device only)
     - ``2E 00 00 05`` → ``3E 0C 00 00 00 00 04 2E 00 00 05 43 3C``
     - ``2F 00 00`` arrives → firmware notifies; only the transport ACK → firmware does not notify
       (harmless: the app never waits for ``2F``)
   * - Headset / L-R threshold (``08``, ``09``): what the headset does at that level
     - ``22 08`` → ``3E 0C 00 00 00 00 02 22 08 38 3C``; ``22 09`` →
       ``3E 0C 00 00 00 00 02 22 09 39 3C``
     - Note the threshold byte (last one or two bytes of ``23 08``/``23 09``), then let the battery
       run down while observing ``25``: the headset's low-battery prompt / LED starting at the
       first level below the threshold → it is the headset's own low-battery level; no behaviour
       change there → it is informational only (the app ignores it either way)
   * - AUTO_STANDBY capability length
     - ``20 00`` (table 2) → ``3E 0E 00 00 00 00 02 20 00 30 3C``
     - ``21 00 00`` (3 bytes) → layout as documented; longer reply → firmware appends bytes the app
       ignores (record them)
   * - Second address of SMART_PHONE_AND_CONNECTED_DEVICE_INFORMATION
     - ``10 07`` → ``3E 0C 00 00 00 00 02 10 07 25 3C``
     - Address 2 equals the headset's classic BD address seen by the phone → "Device bd address" is
       the headset itself; equals another paired source → it is that source
