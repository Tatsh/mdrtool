.. _power-and-common-power-and-common-groups:

Power and COMMON groups
=======================

Unverified against hardware; read from Sound Connect 13.4.0. Class names are the obfuscated names
in that build. Framing, data types and the inverted ``EnableDisable`` / ``OnOffSettingValue`` enums
are in ``docs/transport.md``. ``CONNECT_*`` (protocol info, support functions, device info) is
documented elsewhere.

Notation: payload bytes, ``|`` between fields, hex. Every payload starts
``opcode | inquired type``. "Exact" = the app's validator rejects any other length.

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

Opcode tables: ``tandemfamily/message/mdr/v{1,2}/table{1,2}/Command.java``. In v1 table 1
``COMMON_GET_BATTERY_LEVEL`` and ``COMMON_RET_BATTERY_LEVEL`` are written as ``BSON.NUMBER_INT``
(``0x10``) and ``BSON.TIMESTAMP`` (``0x11``).

.. _power-and-common-who-parses-what:

Who parses what
~~~~~~~~~~~~~~~

Java message classes: v1 ``em0``/``gm0``, v2 COMMON ``sm0``, v2 table-1 POWER ``jn0``, v2 table-2
POWER ``ao0``. Kotlin Multiplatform (KMP) parsers/serializers: v1 COMMON ``fi0`` (battery), ``bi0``
(connection status), v1 SYSTEM ``gi0``, v2 COMMON ``ni0``, v2 table-1 POWER ``ti0``, v2 table-2
POWER ``cj0``. The v2 dispatchers (``v2/table1/c.java``, ``v2/table2/c.java``) hand selected
inquired types straight to KMP (``v2/table1/a`` + set in ``v2/table1/b``, likewise
``v2/table2/b``):

.. list-table::
   :header-rows: 1

   * - Table
     - Opcodes
     - Types handled only by KMP
   * - v2 T1 POWER
     - ``21``, ``23``, ``25``, ``27``, ``29``
     - ``04``, ``05``, ``0D``, ``0E``
   * - v2 T1 COMMON
     - ``19``
     - ``0A``
   * - v2 T2 POWER
     - ``21``, ``22``, ``23``, ``25``, ``29``
     - ``03``
   * - v1 T1 SYSTEM
     - ``F1``, ``F3``, ``F5``, ``F7``, ``F9``
     - ``03``, ``04`` (``v1/table1/a.b()``)

The Java ``PowerInquiredType`` / ``CommonInquiredType`` enums do not list these KMP-only types;
their meaning comes from the KMP class names (``PowerGetAutoPowerOffParam`` etc.) and the
repositories in ``mdr/kmp/feature/tandem/repository/**``.

.. _power-and-common-shared-enums:

Shared enums
------------

.. list-table::
   :header-rows: 1

   * - Enum (class)
     - Values
   * - v1 ``BatteryChargingStatus`` (``v1/table1/param``, KMP
       ``v1/table1/power/ProtocolBatteryChargingStatus``)
     - ``00`` NOT_CHARGING, ``01`` CHARGING, ``F0`` UNKNOWN
   * - v2 ``BatteryChargingStatus`` (``v2/table1/power/param``, KMP
       ``ProtocolBatteryChargingStatus``)
     - ``00`` NOT_CHARGING, ``01`` CHARGING, ``02`` UNKNOWN, ``03`` CHARGED
   * - ``CommonStatus`` (``tandemfamily/mdr/param``), KMP v1 ``ProtocolStatus``, v2
       ``EnableDisable``
     - ``00`` ENABLE, ``01`` DISABLE
   * - v2 ``OnOffSettingValue`` / KMP ``ProtocolOnOff``
     - ``00`` ON, ``01`` OFF
   * - v1 ``PowerSavingModeSettingValue``, KMP v1 ``ProtocolSettingValueOnOff``
     - ``00`` OFF, ``01`` ON (not inverted)
   * - v2 ``RequestResult`` / KMP ``ProtocolRequestResult``
     - ``00`` ACCEPTED, ``01`` DECLINED
   * - v1 ``ConnectionStatus``, v2 ``CommonConnectionStatus``
     - ``00`` NOT_CONNECTED, ``01`` CONNECTED
   * - ``AudioCodec`` (v1 ``v1/table1/param``, v2 ``v2/table1/common/param``)
     - ``00`` UNSETTLED, ``01`` SBC, ``02`` AAC, ``10`` LDAC (``BSON.NUMBER_INT``), ``20`` APT_X,
       ``21`` APT_X_HD, ``30`` LC3 (v2 only), ``FF`` OTHER
   * - ``UpscalingEffectType``
     - ``00`` DSEE_HX, ``01`` DSEE, ``02`` DSEE_HX_AI, ``03`` DSEE_ULTIMATE (v2 only)
   * - ``UpscalingEffectStatus``
     - ``00`` OFF, ``01`` VALID, ``02`` INVALID
   * - ``DeviceSpecialMode`` (v2, KMP ``ProtocolDeviceSpecialMode``)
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
   * - KMP ``ProtocolUsbOverheatDetectionStatus`` (T2)
     - ``00`` OVERHEATING, ``01`` NOT_OVERHEATING

``FF`` (and v2 ``AudioCodec`` ``FE``) is ``OUT_OF_RANGE``, the app's "invalid" sentinel; validators
reject it.

.. _power-and-common-v1-common-table-1:

v1 COMMON (table 1)
-------------------

All v1 classes are in ``em0`` (built/parsed by ``g(byte[])``, no length validators). KMP
counterparts (``fi0``, ``bi0``) check exact lengths.

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Get battery
     - ``10`` | type
     - ``em0/f``; KMP ``fi0/b``, ``fi0/d``, ``fi0/f`` (exact 2)
   * - Ret / ntfy battery, type ``00`` BATTERY or ``02`` CRADLE_BATTERY
     - ``11``/``13`` | type | level | charging
     - ``em0/t1``, ``em0/s0``, ``gm0/g``, ``gm0/l``; KMP ``fi0/n``, ``fi0/p``, ``fi0/h``, ``fi0/j``
       (exact 4)
   * - Ret / ntfy battery, type ``01`` LEFT_RIGHT_BATTERY
     - ``11``/``13`` | ``01`` | L level | L charging | R level | R charging
     - ``gm0/w``; KMP ``fi0/r``, ``fi0/l`` (exact 6)
   * - Get upscaling effect
     - ``14`` | ``00``
     - ``em0/k0``
   * - Ret / ntfy upscaling effect
     - ``15``/``17`` | ``00`` | UpscalingEffectType | UpscalingEffectStatus
     - ``em0/y2``, ``em0/l1``
   * - Get audio codec
     - ``18`` | ``00``
     - ``em0/c``
   * - Ret / ntfy audio codec
     - ``19``/``1B`` | ``00`` | AudioCodec
     - ``em0/q1``, ``em0/p0``
   * - Get Bluetooth device info
     - ``1C`` | info type
     - ``em0/g``
   * - Ret Bluetooth device info
     - ``1D`` | info type | len (u8) | UTF-8 string (len ≤ 128)
     - ``em0/u1`` (reads with ``mo0.a.b(…, 2, 128)``)
   * - Power off
     - ``22`` | ``00`` | ``01`` USER_POWER_OFF
     - ``em0/m3``, ``PowerOffSettingValue`` (``00`` NO_USE, ``01`` USER_POWER_OFF)
   * - Get L/R connection status
     - ``24`` | ``01``
     - ``em0/j``; KMP ``bi0/b``
   * - Ret / ntfy L/R connection status
     - ``25``/``27`` | ``01`` | left ConnectionStatus | right ConnectionStatus
     - ``em0/x1``, ``em0/t0``, ``gm0/x``; KMP ``bi0/f``, ``bi0/d`` (exact 4)
   * - Get concierge data
     - ``28`` | ``00`` [| ASCII, ≤ 64 bytes]
     - ``em0/i`` (the app sends no string)
   * - Ret concierge data
     - ``29`` | ``00`` | string (rest of payload, ≤ 1024)
     - ``em0/w1``
   * - Set link control (keep alive)
     - ``2E`` | ``00`` KEEP_ALIVE | CommonStatus | minutes (u8)
     - ``em0/g3``, ``gm0/v``
   * - Ntfy link control
     - ``2F`` | ``00`` | CommonStatus
     - ``em0/w0``, ``gm0/u``

Inquired types: ``BatteryInquiredType`` ``00``/``01``/``02``; ``ConnectionStatusInquiredType``
``01`` LEFT_RIGHT_CONNECTION_STATUS (no ``00``); ``CommonCapabilityInquiredType`` and
``PowerOffInquiredType`` ``00`` FIXED_VALUE; ``LinkControlInquiredType`` ``00`` KEEP_ALIVE;
``BluetoothDeviceInfoType`` ``00`` BLUETOOTH_DEVICE_ADDRESS (string must parse as a BD address,
``com.sony.songpal.util.a.a``), ``01`` BLE_HASH_VALUE. Level is a u8 percentage
(``com.sony.songpal.util.e.l``).

App use: battery ``V1BatteryRepository``, ``V1LRBatteryRepository``, ``V1CradleBatteryRepository``
(GET → wait ``11``, observe ``13``) and Java ``b00/a``..``c``; connection status
``V1LRConnectionStatusRepository``; codec ``k00/a``; upscaling ``z40/a``; BT device info ``fv/d``
(capability fetch for BLE setup, ``fv/a``); concierge ``z50/r0.U()`` (see "Concierge data" below);
power off ``b30/a``; keep alive ``i20/a`` / ``i20/b`` (below).

.. _power-and-common-concierge-data:

Concierge data
~~~~~~~~~~~~~~

The concierge string (v1 ``29 00 …``, v2 ``13 00 …``) is a **JSON object**, opaque to the app
except for an optional ``network`` member. It is fetched only when the user opens Help from the
dashboard (``MdrApplication.I2``: ``ConciergeContextData.r()`` = screen DASHBOARD + type HELP) and
the device lists support function CONCIERGE_DATA (v1 ``0x22``, v2 ``0x10`` written as
``BSON.NUMBER_INT``; ``DeviceCapabilityTableset1.k0``, ``tableset2/p.k0``). Path: ``n00/b`` (v1) /
``o00/b`` (v2) → ``concierge/b`` → ``ConciergeContextData.s`` → ``concierge/c.f`` → ``xh/f.g`` →
``ConciergeWrapper.e``, which parses it with Gson as a JSON object (``yh/a.a``), masks
``network.ipAddr``, ``subnetMask``, ``primaryDns``, ``secondaryDns``, ``defaultGateway``, their
``…Ipv6`` forms, ``linkLocalAddrIpv6`` and ``ssid``, and sends the result as the ``json`` property
of the target device in the Sony support (concierge) request. Without the support function the app
uses ``m00/b``, which returns null.

.. _power-and-common-keep-alive-eco-timer:

Keep alive ("eco timer")
~~~~~~~~~~~~~~~~~~~~~~~~

``i20/a.b(int)`` sends ``2E 00 00 <min>`` (ENABLE) and ``i20/a.a()`` sends ``2E 00 01 00``
(DISABLE). Callers only ever pass 5 (``concierge/instructionguide/o``,
``MdrCardSecondLayerBaseActivity``): while those screens are open the app asks the headset not to
power itself off. The v2 equivalent is POWER type ``07`` below. ``i20/b`` parses a ``2F 00``
notification into state ``h20/a``, which nothing else reads, and the sender does not wait for it
(``i20/a.c`` sends with ``zl0/e.l`` and returns); whether v1 firmware sends ``2F`` is under
:ref:`Hardware verification <power-and-common-hardware-verification>`.

.. _power-and-common-v1-system-power-saving-mode-and-auto-power-off:

v1 SYSTEM: power saving mode and auto power off
-----------------------------------------------

Other SYSTEM types belong to other documents.

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Get capability
     - ``F0`` | ``02``
     - ``em0/f0``
   * - Ret capability, power saving
     - ``F1`` | ``02`` | setting type (``00`` ON_OFF)
     - ``em0/t2`` inner ``c``
   * - Get status / param
     - ``F2`` / ``F6`` | ``02``
     - ``em0/i0``, ``em0/h0``
   * - Ret / ntfy status, power saving
     - ``F3``/``F5`` | ``02`` | CommonStatus
     - ``em0/w2``, ``em0/j1``, ``gm0/k0``
   * - Ret / ntfy / set param, power saving
     - ``F7``/``F9``/``F8`` | ``02`` | ``00`` ON_OFF | value (``00`` OFF, ``01`` ON)
     - ``em0/v2``, ``em0/i1``, ``em0/r3``, ``gm0/h0``
   * - Get capability / status / param, auto power off
     - ``F0``/``F2``/``F6`` | ``04``
     - KMP ``gi0/b``, ``gi0/j``, ``gi0/f``
   * - Ret capability, auto power off
     - ``F1`` | ``04`` | N | N × ElementId
     - ``gi0/v`` (exact 3 + N)
   * - Ret / ntfy status, auto power off
     - ``F3``/``F5`` | ``04`` | ProtocolStatus
     - ``gi0/d0``, ``gi0/r`` (exact 3)
   * - Ret / ntfy / set param, auto power off
     - ``F7``/``F9``/``F8`` | ``04`` | ``01`` ACTIVE_AND_SELECT_TIME_ID | active ElementId |
       last-selected ElementId
     - ``gi0/z``, ``gi0/n``, ``gi0/h0`` (exact 5)

App use: power saving ``e30/a`` (state), ``e30/b`` (set); auto power off
``V1AutoPowerOffRepository`` (GET status → ``F3``, GET param → ``F7``, observes ``F5``/``F9``).
"Active" is the element in effect (including "disabled" and "when removed from ears"); "last
selected" is the time the user last chose, kept so the UI can restore it.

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
     - DISCONNECT_GATT_REQUEST (KMP only)
     - —
     - —
     - ``19`` only

Allowed types per opcode come from ``sm0/a`` (GET_CAP), ``sm0/j`` (RET_CAP), ``sm0/b``
(GET_STATUS), ``sm0/n`` (RET_STATUS), ``sm0/i`` (NTFY_STATUS), ``sm0/t`` (SET_PARAM), ``sm0/c``
(NTFY_PARAM).

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Get capability
     - ``10`` | type (``04``, ``07``, ``09``)
     - ``sm0/a`` (exact 2)
   * - Ret capability BLE_SETUP
     - ``11`` | ``04`` | BD address (17 ASCII, ``XX:XX:XX:XX:XX:XX``) | BLE hash value (8 ASCII)
     - ``sm0/k`` (exact 27)
   * - Ret capability SMART_PHONE_AND_CONNECTED_DEVICE_INFORMATION
     - ``11`` | ``07`` | smartphone BD address (17 ASCII) | connected-device BD address (17 ASCII)
     - ``sm0/m`` (exact 36)
   * - Ret capability DISPLAY_FW_VERSION
     - ``11`` | ``09`` | len (u8, ≤ 128) | UTF-8 version string
     - ``sm0/l``, ``v2/table1/e``
   * - Get status
     - ``12`` | type (``00``, ``01``, ``02``, ``03``, ``06``)
     - ``sm0/b``; KMP ``ni0/b``, ``ni0/d`` (exact 2)
   * - Ret status CONCIERGE
     - ``13`` | ``00`` | UTF-8 string (rest, ≥ 1 byte)
     - ``sm0/p``
   * - Ret / ntfy status CONNECTION_STATUS
     - ``13``/``15`` | ``01`` | left | right (CommonConnectionStatus)
     - ``sm0/q``, ``sm0/f``; KMP ``ni0/n``, ``ni0/j`` (exact 4)
   * - Ret / ntfy status AUDIO_CODEC
     - ``13``/``15`` | ``02`` | AudioCodec
     - ``sm0/o``, ``sm0/e`` (exact 3)
   * - Ret / ntfy status UPSCALING_EFFECT
     - ``13``/``15`` | ``03`` | UpscalingEffectType | UpscalingEffectStatus
     - ``sm0/s``, ``sm0/h`` (exact 4)
   * - Ret / ntfy status DEVICE_SPECIAL_MODE
     - ``13``/``15`` | ``06`` | N | N × DeviceSpecialMode
     - ``sm0/r``, ``sm0/g``; KMP ``ni0/p``, ``ni0/l`` (exact 3 + N)
   * - Set param CONNECTION_ESTABLISHED_TIME
     - ``18`` | ``05`` | status | Unix time (u64 BE, s) | UTC year (u16 BE) | month | day | hour |
       minute | second | TZ hours (i8) | TZ minutes (i8)
     - ``sm0/u``; KMP ``ni0/r`` (exact 20)
   * - Ntfy param CONNECTION_ESTABLISHED_TIME
     - ``19`` | ``05``
     - ``sm0/c``; KMP ``ni0/f`` (exact 2)
   * - Ntfy param TANDEM_RECONNECTION_REQUEST
     - ``19`` | ``08`` | RequestType | BD address (17 ASCII)
     - ``sm0/d`` (reads bytes 3..19, no length check)
   * - Ntfy param DISCONNECT_GATT_REQUEST
     - ``19`` | ``0A``
     - KMP ``ni0/h`` (exact 2)

Notes:

- Connection established time: ``V2ConnectionEstablishedTimeRepository`` sends ``18 05 …`` with
  status VALID and waits for ``19 05``. Month is 1–12; time zone is
  ``TimeZone.getDefault().getRawOffset()`` in minutes split into ``/ 60`` and ``% 60``
  (``connectionestablishedtime/a``), so DST is not included and both parts are negative west of
  UTC.

- Disconnect GATT request: ``V2DisconnectGattRequestRepository`` only observes ``19 0A``; the
  headset asks the app to drop its BLE GATT link.

- Tandem reconnection request: ``l40/a`` stores ``k40.a(requestType, address)`` and logs
  ``SettingItem$ReceivedActionRequest.REQUEST_TYPE``; ``ol0/b.j`` acts on it (only when support
  function TANDEM_RECONNECTION_REQUEST ``0x1A`` is listed, ``tableset2/p.U1``):

.. list-table::
   :header-rows: 1

   * - RequestType
     - App action
   * - ``00`` UNDER_CONFIRMATION
     - shows the "connecting" dialog (``vim/u.T`` → ``showConnectingDialog``)
   * - ``01`` EXECUTE
     - ``q0.u1(address)`` → ``q0.Z``: disconnects every Tandem link, then reconnects the same
       device over the same transport (GATT if the current link is GATT, else SPP; ``q0.N0`` →
       ``u0``). The address argument is not used

- BLE setup / phone info / display FW version: stored by ``hv/a`` into
  ``DeviceCapabilityTableset2Builder`` (``v()`` BD address, ``u()`` BLE hash, ``F()`` display FW
  version). For SMART_PHONE_AND_CONNECTED_DEVICE_INFORMATION, wire address 1 (bytes 2–18,
  ``sm0/m.e``) → ``J0()`` → ``o0.b()`` → ``p.g2()``, labelled "Phone bd address", and wire address
  2 (bytes 19–35, ``sm0/m.c``) → ``D()`` → ``o0.a()`` → ``p.y2()``, labelled "Device bd address"
  (capability dump ``a60/a``, case "Phone and connected device information for classic"; holder
  built in ``DeviceCapabilityTableset2Builder`` as ``new o0(D0, C0)``). ``y2()`` has no other
  reader. The smartphone address (``g2()``) is used as the phone ID by auto-switch
  (``LasDatabaseAccessor``) and auto-play (``sharedkernel/autoplay/a``, field
  ``smartphoneBDAddress``).

- Quirk: ``sm0/j.b`` is ``(… opcode == 0x11 && (type == 04 || type == 07)) || type == 09``, so any
  payload whose second byte is ``09`` passes that check.

App use: concierge ``a60/k1.v0()``; L/R connection ``v00/a``, ``V2LRConnectionStatusRepository``
(GET → ``13``, observes ``15``); codec ``l00/a``; upscaling indicator ``a50/a``; special mode
``b10/a``, ``V2DeviceSpecialModeRepository``.

.. _power-and-common-v2-power-table-1-powerinquiredtype:

v2 POWER, table 1 (``PowerInquiredType``)
-----------------------------------------

.. list-table::
   :header-rows: 1

   * - Type
     - Name
     - Messages
     - Repository / handler
   * - ``00``
     - BATTERY
     - status get/ret/ntfy
     - ``V2BatteryRepository``
   * - ``01``
     - LEFT_RIGHT_BATTERY
     - status get/ret/ntfy
     - ``V2LRBatteryRepository``
   * - ``02``
     - CRADLE_BATTERY
     - status get/ret/ntfy
     - ``V2CradleBatteryRepository``
   * - ``03``
     - POWER_OFF
     - SET_STATUS
     - ``c30/a``
   * - ``04``
     - AUTO_POWER_OFF (KMP)
     - cap, status, param, set param
     - ``V2AutoPowerOffRepository``
   * - ``05``
     - AUTO_POWER_OFF_WITH_WEARING_DETECTION (KMP)
     - cap, status, param, set param
     - ``V2AutoPowerOffWithWearingDetectionRepository``
   * - ``06``
     - POWER_SAVE_MODE
     - status, param, set param
     - ``f30/a``, ``f30/b``
   * - ``07``
     - LINK_CONTROL (keep alive)
     - SET_STATUS, NTFY_STATUS
     - ``j20/a``, ``j20/b``
   * - ``08``
     - BATTERY_WITH_THRESHOLD
     - status get/ret/ntfy
     - ``V2BatteryRepository``
   * - ``09``
     - LR_BATTERY_WITH_THRESHOLD
     - status get/ret/ntfy
     - ``V2LRBatteryRepository``
   * - ``0A``
     - CRADLE_BATTERY_WITH_THRESHOLD
     - status get/ret/ntfy
     - ``V2CradleBatteryRepository``
   * - ``0B``
     - BATTERY_SAFE_MODE
     - cap, param, set param
     - ``e00/a``, ``e00/b``
   * - ``0C``
     - CARING_CHARGE
     - status, param, set param
     - ``i00/a``, ``i00/b``
   * - ``0D``
     - BT_STANDBY (KMP)
     - status, param, set param
     - ``V2BTStandbyRepository``
   * - ``0E``
     - STAMINA
     - cap, status, param, set param
     - ``V2StaminaRepository``
   * - ``0F``
     - AUTOMATIC_TOUCH_PANEL_BACKLIGHT_TURN_OFF
     - status, param, set param
     - ``V2AutomaticTouchPanelBacklightTurnOffRepository``

Java ``PowerInquiredType`` writes ``0B``..``0F`` as ``BSON.REGEX`` (11), ``BSON.REF`` (12),
``BSON.SYMBOL`` (14), ``BSON.CODE_W_SCOPE`` (15). Type names for ``04``, ``05``, ``0D`` come from
KMP classes ``ti0/*`` only.

.. _power-and-common-batteries:

Batteries
~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Get status
     - ``22`` | type
     - ``jn0/c``; KMP ``ti0/f0``, ``n0``, ``j0``, ``h0``, ``p0``, ``l0``
   * - Ret / ntfy ``00``, ``02``
     - ``23``/``25`` | type | level (0–100) | charging
     - ``jn0/z``, ``e0``, ``h``, ``m`` (exact 4); KMP ``ti0/f3``, ``j3``, ``p1``, ``t1``
   * - Ret / ntfy ``08``, ``0A``
     - ``23``/``25`` | type | level | charging | threshold (0–100)
     - ``jn0/b0``, ``f0``, ``j``, ``n`` (exact 5); KMP ``ti0/h3``, ``l3``, ``r1``, ``v1``
   * - Ret / ntfy ``01``
     - ``23``/``25`` | ``01`` | L level | L charging | R level | R charging
     - ``jn0/g0``, ``o`` (exact 6); KMP ``ti0/n3``, ``x1``
   * - Ret / ntfy ``09``
     - ``23``/``25`` | ``09`` | L level | L charging | R level | R charging | L threshold | R
       threshold
     - ``jn0/i0``, ``q`` (exact 8); KMP ``ti0/p3``, ``z1``

The connection bridge (``platform/connection/connection/bridge/c``) picks the ``*_WITH_THRESHOLD``
type when the device lists support function ``BATTERY_LEVEL_WITH_THRESHOLD`` (``0x28``), ``LR_…``
(``0x29``), ``CRADLE_…`` (``0x2A``), else the plain one for ``BATTERY_LEVEL_INDICATOR`` (``0x20``),
``LEFT_RIGHT_…`` (``0x21``), ``CRADLE_…`` (``0x22``). Each repository sends GET (``22``), waits for
``23`` of the same type, then observes ``25``.

Threshold is a battery percentage (0–100). The app interprets it only for the cradle, as "level
below threshold = low":

.. list-table::
   :header-rows: 1

   * - Type
     - What the app does with the threshold
     - Source
   * - ``0A`` CRADLE_BATTERY_WITH_THRESHOLD
     - ``a00/e.d()`` = level < threshold; when true and the device lists ``0x2A``
       (``tableset2/p.G1``), the app posts the OS notification ``CS_Notification_Description`` "The
       battery level of the %s charging case is low. Charging recommended." (channel
       CHARGE_SUGGEST)
     - ``c00/d``, ``jq/a.e``, ``nj/a.p``, strings.xml
   * - ``08`` BATTERY_WITH_THRESHOLD
     - stored in ``a00/a.c()`` (printed as "Threshold"), no reader; the Java handler also forces
       charging status to NOT_CHARGING (``c00/b.w``); the KMP ``V2BatteryRepository`` keeps it in
       ``BatteryInfo.threshold`` without a reader
     - ``c00/b``, ``a00/a``, ``of0/b``
   * - ``09`` LR_BATTERY_WITH_THRESHOLD
     - stored per side in ``a00/a.c()``, no reader
     - ``c00/f``

What the headset itself does at its threshold is under
:ref:`Hardware verification <power-and-common-hardware-verification>`.

.. _power-and-common-power-off-and-keep-alive:

Power off and keep alive
~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Power off
     - ``24`` | ``03`` | ``01`` USER_POWER_OFF
     - ``jn0/p0`` (exact 3, value must be ``01``)
   * - Keep alive on / off
     - ``24`` | ``07`` | EnableDisable | ``05``
     - ``jn0/o0`` (exact 4, last byte must be ``05``)
   * - Keep alive state
     - ``25`` | ``07`` | EnableDisable
     - ``jn0/r`` (exact 3)

v2 ``PowerOffSettingValue`` also has ``FF`` FACTORY_POWER_OFF, which the validator rejects.
``j20/a`` only accepts 5 minutes and always writes ``05``.

.. _power-and-common-auto-power-off-04-05:

Auto power off (``04``, ``05``)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Get capability / status / param
     - ``20`` / ``22`` / ``26`` | type
     - KMP ``ti0/b``, ``h``; ``f``, ``l``; ``d``, ``j``
   * - Ret capability
     - ``21`` | type | N | N × element
     - ``ti0/b2``, ``h2`` (exact 3 + N)
   * - Ret / ntfy status
     - ``23``/``25`` | type | EnableDisable
     - ``ti0/f2``, ``l2``, ``t0``, ``x0`` (exact 3)
   * - Ret / ntfy / set param
     - ``27``/``29``/``28`` | type | current element | last-selected element
     - ``ti0/d2``, ``j2``, ``r0``, ``v0``, ``r3``, ``t3`` (exact 4)

Element enum is ``ProtocolAutoPowerOffElement`` for ``04``,
``ProtocolAutoPowerOffWearingDetectionElement`` for ``05``. The repositories send ``22 04`` /
``22 05`` as literal bytes and observe ``25`` and ``29``. Support functions: AUTO_POWER_OFF
``0x24``, AUTO_POWER_OFF_WITH_WEARING_DETECTION ``0x25``.

.. _power-and-common-onoff-settings-06-0c-0d-0e-0f:

On/off settings (``06``, ``0C``, ``0D``, ``0E``, ``0F``)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Get status / param
     - ``22`` / ``26`` | type
     - ``jn0/c``, ``jn0/b``; KMP ``ti0/x``, ``v``, ``t``, ``r``, ``d0``, ``b0``, ``p``, ``n``
   * - Ret / ntfy status
     - ``23``/``25`` | type | EnableDisable
     - ``jn0/j0`` (``06``), ``jn0/d0``, ``jn0/l`` (``0C``, ``0E``, ``0F``), ``jn0/s`` (ntfy
       ``06``); KMP ``ti0/x2``, ``t2``, ``d3``, ``p2``, ``j1``, ``f1``, ``n1``, ``b1`` (exact 3)
   * - Ret / ntfy / set param
     - ``27``/``29``/``28`` | type | OnOffSettingValue
     - ``jn0/x``, ``jn0/f``, ``jn0/m0``; KMP ``ti0/v2``, ``r2``, ``b3``, ``n2``, ``h1``, ``d1``,
       ``l1``, ``z0``, ``z3``, ``x3``, ``b4``, ``v3`` (exact 3)
   * - Stamina capability
     - ``20`` | ``0E`` → ``21`` | ``0E`` | N | N × ProtocolPowerExclusiveFunction
     - ``jn0/a``; KMP ``ti0/z``, ``ti0/z2``

Status = whether the setting can be changed now; param = the setting. Support functions:
POWER_SAVING_MODE_ON_OFF ``0x26``, CARING_CHARGE ``0x2C``, BT_STANDBY ``0x2D``, STAMINA ``0x2E``,
AUTOMATIC_TOUCH_PANEL_BACKLIGHT_TURN_OFF ``0x2F``.

Stamina and BT standby are tied to the ALERT group: the stamina capability lists functions Stamina
switches off, and switching triggers fixed alerts ``82``
CAUTION_FOR_SETTINGS_STAMINA_FROM_ON_TO_OFF, ``83`` …_NO_LIGHTING_MODE, ``84`` …_FROM_OFF_TO_ON,
``85`` …_FROM_OFF_TO_ON_NO_LIGHTING_MODE (KMP ``AlertFixedMessageType``; ``84``/``85`` are written
as ``Imgproc.COLOR_BGR2YUV_YV12`` = 132 and ``COLOR_RGBA2YUV_YV12`` = 133;
``reference/commands.json`` has all four, 130–133). BT standby uses flexible alert ``0A``
CAUTION_FOR_FUNCTIONS_THAT_ARE_EXCLUSIVE_WITH_BT_STANDBY_OFF (``repository/v2/alert/e``), answered
through ``V2AlertSignalFlowKt`` (``V2BTStandbyRepository$replyAlert$2``).

.. _power-and-common-battery-safe-mode-0b:

Battery safe mode (``0B``)
~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Get capability
     - ``20`` | ``0B``
     - ``jn0/a``
   * - Ret capability
     - ``21`` | ``0B`` | battery threshold (0–100) | N1 | N1 × table-1 FunctionType | N2 | N2 ×
       table-2 FunctionType
     - ``jn0/u`` (exact 5 + N1 + N2)
   * - Get param
     - ``26`` | ``0B``
     - ``jn0/b``
   * - Ret / ntfy param
     - ``27``/``29`` | ``0B`` | setting OnOff | effect active OnOff
     - ``jn0/w``, ``jn0/e`` (exact 4)
   * - Set param
     - ``28`` | ``0B`` | setting OnOff | BatterySafeModeEffectStatusControl
     - ``jn0/l0`` (exact 4)

``e00/b`` sends ``28 0B <on/off> 00`` to change the setting and ``28 0B 00 01`` (ON,
TURN_OFF_THE_EFFECT) to stop an active effect. ``hv/a`` stores the threshold and both function
lists in ``tableset2/i`` ("BatteryLevelThreshold"); ``sx/n`` uses "effect active" to grey out other
settings. The UI name is "Auto Power Save" (``APS_Title``); the threshold is the battery level at
or below which power save mode starts and the function lists are the settings it changes: ``ln/c``
shows ``APS_Info_Msg`` "Reduces power consumption to extend headphone use time when the battery
level reaches %d%% or below. The settings for the following features will be automatically
changed." with ``%d`` = ``e00/b.c()`` (via ``qv/e.c``). No status messages (``jn0/c`` rejects
GET_STATUS for ``0B``). Support function BATTERY_SAFE_MODE ``0x2B``.

.. _power-and-common-v2-power-table-2-powerinquiredtype:

v2 POWER, table 2 (``PowerInquiredType``)
-----------------------------------------

.. list-table::
   :header-rows: 1

   * - Type
     - Name
     - Support function (table 2)
     - Handler
   * - ``00``
     - AUTO_STANDBY
     - ``0x20``
     - ``vz/a``, ``vz/b``
   * - ``01``
     - CARING_CHARGE_WITH_THRESHOLD
     - ``0x22``
     - ``i00/c``, ``i00/d``, ``V2CaringChargeWithThresholdRepository``
   * - ``02``
     - USB_SUBMERSION
     - ``0x23``
     - ``e50/a``
   * - ``03``
     - USB_OVERHEAT_DETECTION (KMP only)
     - ``0x24``
     - ``V2UsbOverheatDetectionRepository``

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Get capability
     - ``20`` | type (``00``..``02``; ``03`` via KMP)
     - ``ao0/a``; KMP ``cj0/h``
   * - Ret capability ``00``
     - ``21`` | ``00`` | AutoStandbyCandidateElement (byte 2 must be ``00``; bytes after it are
       ignored)
     - ``ao0/l``
   * - Ret capability ``01``
     - ``21`` | ``01`` | threshold (1–100)
     - ``ao0/m``; KMP ``cj0/t`` (exact 3)
   * - Ret capability ``02`` / ``03``
     - ``21`` | type | MonitoringCapability
     - ``ao0/n`` (exact 3); KMP ``cj0/z``
   * - Get status
     - ``22`` | type
     - ``ao0/c``; KMP ``cj0/f``, ``cj0/j``
   * - Ret / ntfy status ``00``
     - ``23``/``25`` | ``00`` | EnableDisable
     - ``ao0/s``, ``ao0/i`` (exact 3)
   * - Ret / ntfy status ``01``
     - ``23``/``25`` | ``01`` | EnableDisable | NoticeForBatteryNecessity
     - ``ao0/r``, ``ao0/h``; KMP ``cj0/x``, ``cj0/n`` (exact 4)
   * - Ret / ntfy status ``02``
     - ``23``/``25`` | ``02`` | UsbSubmersionStatus
     - ``ao0/t``, ``ao0/j`` (exact 3)
   * - Ret / ntfy status ``03``
     - ``23``/``25`` | ``03`` | ProtocolUsbOverheatDetectionStatus
     - KMP ``cj0/b0``, ``cj0/r`` (exact 3)
   * - Get param
     - ``26`` | ``00`` or ``01``
     - ``ao0/b``; KMP ``cj0/d``
   * - Ret / ntfy / set param ``00``, ``01``
     - ``27``/``29``/``28`` | type | OnOffSettingValue
     - ``ao0/p``, ``ao0/e``, ``ao0/v``; KMP ``cj0/v``, ``cj0/l``, ``cj0/d0`` (exact 3)
   * - Ntfy param ``02`` / ``03``
     - ``29`` | type | RequestResult (user confirmation)
     - ``ao0/f``; KMP ``cj0/p`` (exact 3)

For USB submersion ``e50/a`` treats ``29 02 00`` (ACCEPTED) as the user having confirmed on the
device and clears its warning state; DECLINED is only logged. The app never sends SET for ``02`` or
``03``.

- AUTO_STANDBY capability: ``ao0/l`` reads byte 2 as the element and rejects any value other than
  ``00``, so a ``count | list`` form (``21 00 01 00``) would fail validation (``01`` is
  OUT_OF_RANGE). The UI text is fixed: ``Auto_Standby_Setting_Description`` "…not in use for
  approx. 15 minutes, the device turns off automatically".

- USB_OVERHEAT_DETECTION (``03``) is KMP-only but has its own enums:
  ``ProtocolMonitoringCapability`` (same values as ``MonitoringCapability``),
  ``ProtocolUsbOverheatDetectionStatus``, ``ProtocolRequestResult`` (``cj0/z``, ``cj0/b0``,
  ``cj0/p``). Its alerts are ``94``/``95`` CAUTION_FOR_USB_OVERHEAT_DETECTION_DURING_NOT_CHARGING /
  _CASE_IN; USB submersion uses ``91``/``92``. The two are independent support functions (``0x23``,
  ``0x24``) checked one after the other in the capability fetch (``hv/e``: USB_SUBMERSION →
  ``Q0(USB_SUBMERSION)``, USB_OVERHEAT_DETECTION → ``G0(iv.a.m())`` = ``20 03`` on table 2) and get
  separate handlers (``e50/a``, ``V2UsbOverheatDetectionRepository``, created by ``wg0/b`` on
  ``PowerRetUsbOverheatDetectionCapability``), so a device can list both.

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

Only firmware behaviour is left; the app code above fixes every layout. Frames are seq 0, built
with ``sony_mdr.encode`` (framing in :doc:`transport.md <transport>`).

.. list-table::
   :header-rows: 1

   * - What to verify
     - Send (payload → frame)
     - Outcome → meaning
   * - v1 keep alive: ``2F`` confirmation of ``2E`` (v1 device only)
     - ``2E 00 00 05`` → ``3E 0C 00 00 00 00 04 2E 00 00 05 43 3C``
     - ``2F 00 00`` arrives → firmware notifies, ``i20/b`` state becomes ENABLE; only the transport
       ACK → firmware does not notify (harmless: the app never waits for ``2F``)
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
