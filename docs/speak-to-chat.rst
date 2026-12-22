.. _speak-to-chat-speak-to-chat-issue-160:

Speak to chat (issue #160)
==========================

Unverified against hardware; read from Sound Connect 13.4.0.

Speak to chat is the app's **"smart talking mode"**: the headphones pause playback and let ambient
sound through when you start talking. It lives in the **SYSTEM** group of **command table 1** (data
type ``DATA_MDR``, ``0x0C``).

.. _speak-to-chat-v2-wh-1000xm5-wh-1000xm6-wf-1000xm5-era:

v2 (WH-1000XM5, WH-1000XM6, WF-1000XM5 era)
-------------------------------------------

Inquired type (``SystemInquiredType``): **``0x02``** ``SMART_TALKING_MODE_TYPE1`` or **``0x0C``**
``SMART_TALKING_MODE_TYPE2``. The device's support-function list says which it implements
(``FunctionType.SMART_TALKING_MODE_TYPE1`` / ``_TYPE2``; the app drives TYPE1 through ``z30/b`` and
TYPE2 through ``b40/b``). All messages below accept either type except the extended parameter,
whose shape differs per type.

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Get capability
     - ``F0`` | type
     - ``on0/a`` (2 bytes)
   * - Capability reply
     - ``F1`` | type | preview (1) | fast (1) | mid (1) | slow (1)
     - ``on0/m0`` (6 bytes)
   * - Get status
     - ``F2`` | type
     - SYSTEM_GET_STATUS
   * - Status reply
     - ``F3`` | type | EnableDisable | effect status
     - ``on0/l1`` (4 bytes)
   * - Status notify
     - ``F5`` | type | EnableDisable | effect status
     - ``on0/e0`` (4 bytes)
   * - Get settings
     - ``F6`` | type
     - SYSTEM_GET_PARAM
   * - Settings reply
     - ``F7`` | type | speak to chat OnOff | preview OnOff
     - ``on0/c1`` (4 bytes)
   * - Set
     - ``F8`` | type | speak to chat OnOff | preview OnOff
     - ``on0/b2`` (4 bytes)
   * - Settings notify
     - ``F9`` | type | speak to chat OnOff | preview OnOff
     - ``on0/v`` (4 bytes)
   * - Get detail
     - ``FA`` | type
     - ``on0/b`` (2 bytes)
   * - Detail reply / set / notify, TYPE1
     - ``FB``/``FC``/``FD`` | ``02`` | sensitivity | voice focus OnOff | mode-out time
     - ``on0/s0``, ``on0/r1``, ``on0/j`` via ``pn0/d`` (5 bytes)
   * - Detail reply / set / notify, TYPE2
     - ``FB``/``FC``/``FD`` | ``0C`` | sensitivity | mode-out time
     - ``on0/t0``, ``on0/s1``, ``on0/k`` via ``pn0/e`` (4 bytes)

- **OnOff** is ``OnOffSettingValue``: ``00`` on, ``01`` off (inverted).

- The two OnOff fields in SET/RET/NTFY_PARAM are **speak to chat on/off** then **preview mode
  on/off**: ``z30/b.f(onOff, previewOnOff)`` / ``b40/b.g`` build ``b2`` with them in that order,
  and ``z30/a`` reads ``c1.e()`` / ``v.e()`` (byte 2) as the mode value and ``.f()`` (byte 3) as
  the preview value. The app always sends both, so set preview to its current value when switching
  the mode.

- **EnableDisable**: ``00`` enabled, ``01`` disabled (whether the function is currently usable).

- **effect status** (``SmartTalkingModeEffectStatus``, byte 3 of RET/NTFY_STATUS): ``00`` not
  active, ``01`` active (the headphones are in "talking" mode right now). ``l1.e()`` reads it;
  ``z30/a`` maps it with ``SmartTalkingEffectStatus.fromTableSet2``.

- **preview** (``SmartTalkingModePreviewType``, capability byte 2): ``00`` not supported, ``01``
  supported.

- **fast / mid / slow** (capability bytes 3–5, unsigned): the mode-out times in **seconds** for
  ``ModeOutTime`` ``00``/``01``/``02``. ``hv/a`` passes ``m0.e()``, ``.f()``, ``.g()`` to the
  capability builder (``tableset2/z0``); ``z30/b.b()`` returns ``{fast, mid, slow, 0}`` (NONE has
  no time) and ``vx/r.u`` shows the value as seconds, or minutes when ≥ 60 (``ql/t.a``). The app
  ignores the capability if any of the three is 0 (``DeviceCapabilityTableset2Builder``).

- **sensitivity** (``DetectSensitivity``): ``00`` auto, ``01`` high, ``02`` low.

- **mode-out time** (``ModeOutTime``, when to resume after you stop talking): ``00`` fast, ``01``
  mid, ``02`` slow, ``03`` none.

- **voice focus** (TYPE1 only): ``z30/b.c`` sends it as the OnOff in ``r1``, logged as
  ``TALKING_MODE_VOICE_FOCUS``. TYPE2 has no voice-focus byte (``pn0/e``, ``b40/b.c``).

.. _speak-to-chat-v1:

v1
--

Inquired type **``0x05``** ``SMART_TALKING_MODE`` in v1 table 1 ``SYSTEM`` (same opcodes
``F0``–``FD``). The message classes in ``em0`` dispatch on the type; for ``05`` they delegate the
body to ``jm0``. The app side is ``y30/a`` (reads) and ``y30/b`` (writes).

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Get capability
     - ``F0`` | ``05``
     - ``em0/f0``
   * - Capability reply
     - ``F1`` | ``05`` | setting type | preview | detail type | [sensitivity type | voice focus
       type | mode-out type | [fast | mid | slow | none]]
     - ``em0/t2.d``
   * - Get status
     - ``F2`` | ``05``
     - ``em0/i0``
   * - Status reply / notify
     - ``F3`` / ``F5`` | ``05`` | CommonStatus | effect status
     - ``em0/w2``, ``em0/j1`` + ``jm0/e``
   * - Get settings
     - ``F6`` | ``05``
     - ``em0/h0``
   * - Settings reply
     - ``F7`` | ``05`` | ``00`` (ON_OFF) | value
     - ``em0/v2`` + ``jm0/c``
   * - Set / settings notify
     - ``F8`` / ``F9`` | ``05`` | parameter | value
     - ``em0/r3``, ``em0/i1`` + ``jm0/d``
   * - Get detail
     - ``FA`` | ``05``
     - ``em0/g0``
   * - Detail reply / set / notify
     - ``FB``/``FC``/``FD`` | ``05`` | ``00`` (TYPE_1) | sensitivity | voice focus | mode-out time
     - ``em0/u2``, ``em0/q3``, ``em0/h1`` + ``jm0/a``, ``jm0/b``

- **Capability**: setting type ``SmartTalkingModeSettingType`` ``00`` ON_OFF; preview
  ``SmartTalkingModePreviewType`` ``00`` not supported, ``01`` supported; detail type
  ``SmartTalkingModeDetailSettingType`` ``00`` TYPE_1. Only when detail type is ``00`` do three
  more bytes follow: ``SmartTalkingModeDetectionSensitivityType`` ``00`` (auto/high/low),
  ``SmartTalkingModeVoiceFocusType`` ``00`` (on/off), ``SmartTalkingModeModeOutTimeType`` ``00``
  (TYPE_1); only when that last one is ``00`` do four unsigned bytes follow: mode-out times in
  seconds for fast, mid, slow, none (``tableset1/l`` logs them as ``ModeOutTimeValue[0..3]``;
  ``y30/b.b()`` returns them and ``vx/r.u`` indexes them by ``SmartTalkingModeModeOutTime``
  ordinal). So the full reply is 12 bytes.

- **CommonStatus**: ``00`` enabled, ``01`` disabled.

- **effect status** (``SmartTalkingModeEffectStatus``): ``00`` not active, ``01`` active.

- **parameter** (``SmartTalkingModeParameterType``): ``01`` mode on/off, ``02`` preview mode
  on/off. Unlike v2, each SET carries one parameter: ``y30/b.a`` sends ``01``, ``y30/b.d`` sends
  ``02``. The settings reply carries only the mode value; ``y30/a`` stores preview as ``OFF`` when
  it reads it (line 65).

- **value** (``SmartTalkingModeSettingValue``): ``00`` off, ``01`` on (**not** inverted, unlike
  v2).

- **Detail**: sensitivity ``DetectionSensitivity`` ``00`` auto, ``01`` high, ``02`` low; voice
  focus ``CommonOnOffSettingValue`` ``00`` off, ``01`` on (``y30/b.c``, ``y30/a`` log it as
  ``TALKING_MODE_VOICE_FOCUS``); mode-out time ``ModeOutTime`` ``00`` fast, ``01`` mid, ``02``
  slow, ``03`` none. A detail type other than ``00`` has no further bytes (``jm0/a``).

- ``em0/u2`` (the detail reply) passes ``SPORTS_RET_EXTENDED_PARAM`` to its constructor, but the
  command table maps ``FB`` to it and it is only ever parsed, so this has no effect on the wire.
