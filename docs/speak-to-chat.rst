.. _speak-to-chat-speak-to-chat:

Speak to chat
=============

Unverified against hardware; read from Sound Connect 13.4.0.

Speak to chat is the app's **"smart talking mode"**: the headphones pause playback and let ambient
sound through when you start talking. It lives in the **SYSTEM** group of **command table 1** (data
type ``DATA_MDR``, ``0x0C``).

.. _speak-to-chat-v2-wh-1000xm5-wh-1000xm6-wf-1000xm5-era:

v2 (WH-1000XM5, WH-1000XM6, WF-1000XM5 era)
-------------------------------------------

Inquired type: **``0x02``** ``SMART_TALKING_MODE_TYPE1`` or **``0x0C``**
``SMART_TALKING_MODE_TYPE2``. The device's support-function list says which it implements. All
messages below accept either type except the extended parameter, whose shape differs per type.

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Get capability
     - ``F0`` | type
     - (2 bytes)
   * - Capability reply
     - ``F1`` | type | preview (1) | fast (1) | mid (1) | slow (1)
     - (6 bytes)
   * - Get status
     - ``F2`` | type
     - SYSTEM_GET_STATUS
   * - Status reply
     - ``F3`` | type | EnableDisable | effect status
     - (4 bytes)
   * - Status notify
     - ``F5`` | type | EnableDisable | effect status
     - (4 bytes)
   * - Get settings
     - ``F6`` | type
     - SYSTEM_GET_PARAM
   * - Settings reply
     - ``F7`` | type | speak to chat OnOff | preview OnOff
     - (4 bytes)
   * - Set
     - ``F8`` | type | speak to chat OnOff | preview OnOff
     - (4 bytes)
   * - Settings notify
     - ``F9`` | type | speak to chat OnOff | preview OnOff
     - (4 bytes)
   * - Get detail
     - ``FA`` | type
     - (2 bytes)
   * - Detail reply / set / notify, TYPE1
     - ``FB``/``FC``/``FD`` | ``02`` | sensitivity | voice focus OnOff | mode-out time
     - (5 bytes)
   * - Detail reply / set / notify, TYPE2
     - ``FB``/``FC``/``FD`` | ``0C`` | sensitivity | mode-out time
     - (4 bytes)

- **OnOff** is ``OnOffSettingValue``: ``00`` on, ``01`` off (inverted).

- The two OnOff fields in SET/RET/NTFY_PARAM are **speak to chat on/off** (byte 2) then **preview
  mode on/off** (byte 3). The app always sends both, so set preview to its current value when
  switching the mode.

- **EnableDisable**: ``00`` enabled, ``01`` disabled (whether the function is currently usable).

- **effect status** (byte 3 of RET/NTFY_STATUS): ``00`` not active, ``01`` active (the headphones
  are in "talking" mode right now).

- **preview** (capability byte 2): ``00`` not supported, ``01`` supported.

- **fast / mid / slow** (capability bytes 3–5, unsigned): the mode-out times in **seconds** for
  ``00``/``01``/``02``. NONE has no time. The value is shown as seconds, or minutes when ≥ 60. The
  app ignores the capability if any of the three is 0.

- **sensitivity**: ``00`` auto, ``01`` high, ``02`` low.

- **mode-out time** (when to resume after you stop talking): ``00`` fast, ``01`` mid, ``02`` slow,
  ``03`` none.

- **voice focus** (TYPE1 only, ``TALKING_MODE_VOICE_FOCUS``): an OnOff value. TYPE2 has no
  voice-focus byte.

.. _speak-to-chat-v1:

v1
--

Inquired type **``0x05``** ``SMART_TALKING_MODE`` in v1 table 1 ``SYSTEM`` (same opcodes
``F0``–``FD``).

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Get capability
     - ``F0`` | ``05``
   * - Capability reply
     - ``F1`` | ``05`` | setting type | preview | detail type | [sensitivity type | voice focus
       type | mode-out type | [fast | mid | slow | none]]
   * - Get status
     - ``F2`` | ``05``
   * - Status reply / notify
     - ``F3`` / ``F5`` | ``05`` | CommonStatus | effect status
   * - Get settings
     - ``F6`` | ``05``
   * - Settings reply
     - ``F7`` | ``05`` | ``00`` (ON_OFF) | value
   * - Set / settings notify
     - ``F8`` / ``F9`` | ``05`` | parameter | value
   * - Get detail
     - ``FA`` | ``05``
   * - Detail reply / set / notify
     - ``FB``/``FC``/``FD`` | ``05`` | ``00`` (TYPE_1) | sensitivity | voice focus | mode-out time

- **Capability**: setting type ``00`` ON_OFF; preview ``00`` not supported, ``01`` supported;
  detail type ``00`` TYPE_1. Only when detail type is ``00`` do three more bytes follow:
  sensitivity ``00`` (auto/high/low), voice focus ``00`` (on/off), mode-out time ``00`` (TYPE_1);
  only when that last one is ``00`` do four unsigned bytes follow: mode-out times in seconds for
  fast, mid, slow, none. So the full reply is 12 bytes.

- **CommonStatus**: ``00`` enabled, ``01`` disabled.

- **effect status**: ``00`` not active, ``01`` active.

- **parameter**: ``01`` mode on/off, ``02`` preview mode on/off. Unlike v2, each SET carries one
  parameter. The settings reply carries only the mode value; preview is stored as ``OFF`` when
  read.

- **value**: ``00`` off, ``01`` on (**not** inverted, unlike v2).

- **Detail**: sensitivity ``00`` auto, ``01`` high, ``02`` low; voice focus ``00`` off, ``01`` on
  (``TALKING_MODE_VOICE_FOCUS``); mode-out time ``00`` fast, ``01`` mid, ``02`` slow, ``03`` none.
  A detail type other than ``00`` has no further bytes.
