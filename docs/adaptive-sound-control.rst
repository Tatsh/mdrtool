.. _adaptive-sound-control-adaptive-sound-control:

Adaptive Sound Control
======================

Unverified against hardware; read from Sound Connect 13.4.0.

Adaptive Sound Control (ASC) is **an app feature**. The phone works out what you are doing and
where you are, then tells the headphones which NC/ASM (and optionally EQ and Speak-to-Chat) setting
to use. The headphones never pick the setting themselves. How the setting is sent depends on the
protocol generation:

- **v2**: the setting goes inside a ``SENSE`` session, as ``SENSE_SET_PARAM`` (``0x78``). It is
  **not** sent as ``NCASM_SET_PARAM``.

- **v1**: the setting is sent as an ordinary ``NCASM_SET_PARAM`` (``0x68``). When the notification
  sound is enabled, ``SENSE_SET_STATUS`` goes first.

For v2 the device uses ``ADAPTIVE_CONTROL_WITH_PARAMETER_NOTIFICATION`` when it supports it,
otherwise ``ADAPTIVE_CONTROL``. Without SENSE support there is no sender.

A local client has to reproduce the policy itself.

.. _adaptive-sound-control-the-apps-policy:

The app's policy
----------------

.. list-table::
   :header-rows: 1

   * - Input
     - Values
     - Source
   * - Activity
     - ``Stay``, ``LStay`` (long stay), ``Walk``, ``Run``, ``Vehicle``, ``None``
     - Sony motion-activity engines, not Google ActivityRecognition
   * - Activity presets in UI
     - ``LongStay``, ``Walking``, ``Running``, ``Vehicle``
     -
   * - Place
     - ``Unknown``, ``Other``, ``Home``, ``Work``, ``Station``
     - geofence / SCF engine
   * - Place icon
     - Home, Office, School, TrainStation, BusStation, Gym, Other
     -
   * - Place switching
     - ``Auto``, ``Manual``
     -

How a change is applied:

- **Activity change**: the preset for that activity is applied, but only while no place is active.
  Activity presets carry only NC/ASM, with no EQ or Speak-to-Chat.

- **Entering a place**: the current setting is saved first. The place preset can carry NC/ASM, an
  EQ preset and Speak-to-Chat on/off.

- **Leaving a place**: the current activity's preset is applied, or the setting saved on entry if
  there is none.

- **Optimization**: with ``ASC_IsOptimizationEnabled`` set, a learned setting can replace the
  preset.

- **What is sent**: NC/ASM only if ASC's NC/ASM part is enabled. EQ only if EQ is available.
  Speak-to-Chat only if it is enabled. All three also require the apply condition (below).

- **Apply condition**: true only when no CSR or MTK update (firmware, voice guidance, voice
  assistant) is blocking other functions. While an update runs, ASC sends nothing.

- **The notify flag** is set when four things hold: the change came from ASC,
  ``ASC_IsNotificationSoundEnabled`` is set, there is something to send, and the apply condition
  passes.

- The device's NC/ASM model selects which body is sent.

.. _adaptive-sound-control-sense-group-command-table-1-datamdr:

SENSE group (command table 1, ``DATA_MDR``)
-------------------------------------------

.. list-table::
   :header-rows: 1

   * - Opcode
     - Name
     - Opcode
     - Name
   * - ``0x70``
     - SENSE_GET_CAPABILITY
     - ``0x71``
     - SENSE_RET_CAPABILITY
   * - ``0x72``
     - SENSE_GET_STATUS
     - ``0x73``
     - SENSE_RET_STATUS
   * - ``0x74``
     - SENSE_SET_STATUS
     - ``0x75``
     - SENSE_NTFY_STATUS
   * - ``0x76``
     - SENSE_GET_PARAM
     - ``0x77``
     - SENSE_RET_PARAM
   * - ``0x78``
     - SENSE_SET_PARAM
     - ``0x79``
     - SENSE_NTFY_PARAM
   * - ``0x7A``
     - SENSE_GET_EXT_INFO
     - ``0x7B``
     - SENSE_RET_EXT_INFO

v1 has only ``0x70``, ``0x71`` and ``0x74``. Heart-rate SENSE types also exist but are outside this
document.

.. _adaptive-sound-control-v2-messages:

v2 messages
~~~~~~~~~~~

**type**: ``00`` ADAPTIVE_CONTROL, ``01`` ADAPTIVE_CONTROL_WITH_PARAMETER_NOTIFICATION.

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Get capability
     - ``70 | type``
   * - Capability
     - ``71 | type | n (≥1) | SenseApplicableFunction × n`` (length n+3)
   * - Start/end session
     - ``74 | type | control``
   * - Status notify
     - ``75 | type | control`` (parsed; no app consumer found)
   * - Set parameters
     - ``78 | type | notify | n (1–FF) | entry × n``
   * - Result (ADAPTIVE_CONTROL)
     - ``79 | 00 | RequestResult``
   * - Result with parameters
     - ``79 | 01 | n | (RequestResult | entry) × n``
   * - Get EQ ext info
     - ``7A | type | 10``
   * - EQ ext info
     - ``7B | type | 10 | EqPresetId | n | u8 × n`` (length n+5)

- **control**: ``00`` START_SETTING, ``01`` END_SETTING.

- **notify** (``OnOffSettingValue``, inverted): ``00`` on (play the ASC notification), ``01`` off.

- **RequestResult**: ``00`` ACCEPTED, ``01`` DECLINED.

- **EQ ext info**: ``n`` u8 values per EQ preset. The app reads them as the preset's band steps.
  The ``UNSPECIFIED`` EQ preset is rejected.

- ``0x72``/``0x73``/``0x76``/``0x77`` have no ADAPTIVE_CONTROL layout; the app accepts any
  payload of length > 1 (see
  :ref:`Hardware verification <adaptive-sound-control-hardware-verification>`).

**entry** = ``SenseApplicableFunction | body``. For ``00``–``08`` the code is the matching
NcAsmInquiredType minus ``0x11``, and the body is that type's ``NCASM_SET_PARAM`` fields from
ValueChangeStatus on (see below), with one exception, ``08``:

.. list-table::
   :header-rows: 1

   * - AF
     - Name
     - Body (bytes)
   * - ``00``
     - NC_ON_OFF_AND_ASM_ON_OFF
     - VCS, effect, NC on/off, ASM mode, ASM on/off (5)
   * - ``01``
     - NC_MODE_SWITCH_AND_ASM_ON_OFF
     - VCS, effect, NcValue, ASM mode, ASM on/off (5)
   * - ``02``
     - NC_ON_OFF_AND_ASM_SEAMLESS
     - VCS, effect, NC on/off, ASM mode, level (5)
   * - ``03``
     - NC_MODE_SWITCH_AND_ASM_SEAMLESS
     - VCS, effect, NcValue, ASM mode, level (5)
   * - ``04``
     - MODE_NC_ASM_AUTO\_…
     - VCS, effect, NcAsmMode, NcValue, ASM mode, level (6)
   * - ``05``
     - MODE_NC_ASM_DUAL_SINGLE\_…
     - VCS, effect, NcAsmMode, NcValue, ASM mode, level (6)
   * - ``06``
     - MODE_NC_ASM_DUAL\_…
     - VCS, effect, NcAsmMode, ASM mode, level (5)
   * - ``07``
     - MODE_NC_NCSS_ASM_DUAL\_…
     - VCS, effect, NcNcssAsmMode, ASM mode, level (5)
   * - ``08``
     - MODE_NC_ASM_DUAL\_…_NA
     - VCS, effect, NcAsmMode, ASM mode, level, **NoiseAdaptiveMode**, NoiseAdaptiveSensitivity (7)
   * - ``10``
     - EQ_PRESET_ID
     - EqPresetId (1)
   * - ``20``
     - SMART_TALKING_MODE
     - OnOffSettingValue (1, ``00`` = on)

``08`` differs from NCASM type ``19``: noise-adaptive is a **NoiseAdaptiveMode** (``00`` ON, ``01``
OFF, ``02`` PAUSED) here, but an NcAsmOnOffValue (``00`` OFF, ``01`` ON) in NCASM. This is by
design, not a decoding slip. PAUSED exists only in the SENSE enum because only ASC pauses
noise-adaptive (step 2 below).

.. _adaptive-sound-control-what-the-app-sends-v2:

What the app sends (v2)
~~~~~~~~~~~~~~~~~~~~~~~

The app sends:

1. **ASC switched on**: ``74 | type | 00``.

2. **Each activity/place change**: ``78 | type | notify | n | entries``.

   - The entries are at most one NC/ASM entry for the device's NC/ASM model, one ``10`` EQ entry
     and one ``20`` Speak-to-Chat entry.

   - The NC/ASM entry always has VCS ``00`` UNDER_CHANGING. Its effect byte comes from the NC/ASM
     send status.

   - NcValue AUTO_SINGLE/AUTO_DUAL is sent as ``03`` AUTO.

   - For ``08``, OFF is sent as ``02`` PAUSED when any activity preset has noise-adaptive ON.

3. **ASC switched off**: ``74 | type | 01``. The app then re-reads EQ and Speak-to-Chat so its UI
   shows what the headphones now use:

   - EQ: ``52 | t`` and ``56 | t`` for the device's EQ type (see :doc:`equalizer.md <equalizer>`).

   - Speak-to-Chat: ``F2 | 0C``, ``F6 | 0C``, ``FA | 0C`` (see :doc:`speak-to-chat.md
     <speak-to-chat>`).

The preset editor follows the same pattern: it sends START_SETTING when opened and END_SETTING when
closed. In between it previews edits as ``78`` with notify ``01``.

Replies:

- **ADAPTIVE_CONTROL**: ``79 | 00 | result`` only refreshes a timestamp in the NC/ASM state holder.
  The app treats what it sent as applied.

- **WITH_PARAMETER_NOTIFICATION**: the app stores what it requested and waits for ``79 | 01 | …``.
  For each of NC/ASM, EQ and Speak-to-Chat: ACCEPTED means the requested value is in effect.
  DECLINED means the value in the returned entry is in effect, and the app shows that value.

.. _adaptive-sound-control-v1-messages:

v1 messages
~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Get capability
     - ``70 | 01``
   * - Capability
     - ``71 | 01 | SenseTableType`` (``01``–``03`` TYPE1–3)
   * - Start
     - ``74 | 01 | 00 | 01``

- ``01`` is ``AUTO_NC_ASM``. The third byte is the common status (``00`` ENABLE). The fourth is the
  setting control (``00`` NO_USE, ``01`` START). There is no END.

- **Use** (on each change): if notify is set, send ``74 01 00 01``.

- Then send NC/ASM as ``68``, with effect ``10`` unless the preset is OFF. Then send EQ and
  Speak-to-Chat through their own features.

- **ASC switched off**: if NC/ASM was managed, NC is set back on (slider 0) with effect ``11``.

.. _adaptive-sound-control-ncasm-group-command-table-1:

NCASM group (command table 1)
-----------------------------

.. _adaptive-sound-control-v2-layouts:

v2
~~

GET: ``60`` / ``62`` / ``66 | type``. STATUS: ``63`` / ``65 | type | EnableDisable``
(``00`` = enabled).

PARAM (``66`` get, ``67`` RET, ``68`` SET, ``69`` NTFY) all use the same layout. Lengths include
the opcode:

::

   67|68|69 | type | VCS | effect | fields...

.. list-table::
   :header-rows: 1

   * - Type
     - Name
     - Fields after ``effect``
     - Len
   * - ``01``
     - NC_ON_OFF
     - NC on/off
     - 5
   * - ``11``
     - NC_ON_OFF_AND_ASM_ON_OFF
     - NC on/off, ASM mode, ASM on/off
     - 7
   * - ``12``
     - NC_MODE_SWITCH_AND_ASM_ON_OFF
     - NcValue, ASM mode, ASM on/off
     - 7
   * - ``13``
     - NC_ON_OFF_AND_ASM_SEAMLESS
     - NC on/off, ASM mode, level
     - 7
   * - ``14``
     - NC_MODE_SWITCH_AND_ASM_SEAMLESS
     - NcValue, ASM mode, level
     - 7
   * - ``15``
     - MODE_NC_ASM_AUTO_NC_MODE_SWITCH_AND_ASM_SEAMLESS
     - NcAsmMode, NcValue, ASM mode, level
     - 8
   * - ``16``
     - MODE_NC_ASM_DUAL_SINGLE\_…
     - NcAsmMode, NcValue, ASM mode, level
     - 8
   * - ``17``
     - MODE_NC_ASM_DUAL\_…
     - NcAsmMode, ASM mode, level
     - 7
   * - ``18``
     - MODE_NC_NCSS_ASM_DUAL\_…
     - NcNcssAsmMode, ASM mode, level
     - 7
   * - ``19``
     - MODE_NC_ASM_DUAL\_…_NA
     - NcAsmMode, ASM mode, level, noise-adaptive on/off, NoiseAdaptiveSensitivity
     - 9
   * - ``21``
     - ASM_ON_OFF
     - ASM mode, ASM on/off
     - 6
   * - ``22``
     - ASM_SEAMLESS
     - ASM mode, level
     - 6
   * - ``30``
     - NC_AMB_TOGGLE
     - ``68 | 30 | Function`` (no VCS or effect)
     - 3

- **``11`` and ``21``** have SET builders, but the app never accepts a ``67``/``69`` (RET/NTFY) of
  these types.

- **``19``**: byte 4 is checked against NcNcssAsmMode, but read back as
  NcAsmMode. A ``02`` there passes validation and then reads as OUT_OF_RANGE; the app's own ``19``
  messages only carry ``00``/``01``.

- **``40`` NC_TEST_MODE** is a STATUS type, not a PARAM type:

  - SET: ``64 | 40 | NcTestModeOperation`` (``00`` start, ``01`` finish).

  - RET/NTFY: ``63``/``65 | 40 | NcTestModeStatus`` (``00`` in test mode, ``01`` out).

- **level** is a u8. It is not range-checked. The range comes from the capability
  below.

Capability ``61``:

.. list-table::
   :header-rows: 1

   * - Types
     - Bytes
   * - ``01``
     - ``61 | 01``
   * - ``12``
     - ``61 | 12 | n | ASM mode × n``
   * - ``13``–``19``, ``22``
     - ``61 | type | n | (ASM mode | min | max | step) × n`` (min 0–FE, max 1–FF, step 1–FF)
   * - ``30``
     - ``61 | 30 | Key``

``11`` and ``21`` have no capability message.

Enums. None of them is inverted:

.. list-table::
   :header-rows: 1

   * - Enum
     - Values
   * - ValueChangeStatus (VCS)
     - ``00`` UNDER_CHANGING, ``01`` CHANGED
   * - NcAsmOnOffValue (effect, on/off fields)
     - ``00`` OFF, ``01`` ON
   * - NcValue
     - ``00`` OFF, ``01`` ON_SINGLE, ``02`` ON_DUAL, ``03`` AUTO, ``04`` AUTO_SINGLE, ``05``
       AUTO_DUAL
   * - NcAsmMode
     - ``00`` NC, ``01`` ASM
   * - NcNcssAsmMode
     - ``00`` NC, ``01`` ASM, ``02`` NcSS
   * - AmbientSoundMode (ASM mode)
     - ``00`` NORMAL, ``01`` VOICE (voice focus)
   * - NoiseAdaptiveSensitivity
     - ``00`` STANDARD, ``01`` HIGH, ``02`` LOW
   * - Function (``30``)
     - ``01`` NC_ASM_OFF, ``02`` NC_ASM, ``03`` NC_OFF, ``04`` ASM_OFF

How the app's send status maps to (VCS, effect): UNDER_CHANGE = (``00``, ``01``), CHANGED =
(``01``, ``01``), ON = (``01``, ``01``), OFF = (``01``, ``00``). In v1 the same statuses map to
NcAsmEffect ``10``, ``11``, ``01``, ``00``.

No v2 NCASM layout has a wind-reduction field, and no enum value for one exists.

.. _adaptive-sound-control-v1-bodies:

v1
~~

``68`` SET, ``67`` RET and ``69`` NTFY share a layout. The app does no length checks:

.. list-table::
   :header-rows: 1

   * - Type
     - Bytes
   * - ``01`` NOISE_CANCELLING
     - ``68 | 01 | NcSettingType | NcSettingValue``
   * - ``02`` NOISE_CANCELLING_AND_AMBIENT_SOUND_MODE
     - ``68 | 02 | NcAsmEffect | NcAsmSettingType | NC value | AsmSettingType | AsmId | ASM value``
   * - ``03`` AMBIENT_SOUND_MODE
     - ``68 | 03 | NcAsmEffect | AsmSettingType | AsmId | ASM value``

- **NC value** depends on NcAsmSettingType:

  - ``00`` ON_OFF: NcOnOffValue (``00`` off, ``01`` on).

  - ``02`` DUAL_SINGLE_OFF: NcDualSingleValue (``00`` off, ``01`` single, ``02`` dual).

  - ``01`` LEVEL_ADJUSTMENT: a level.

- **ASM value** depends on AsmSettingType: ``00`` ON_OFF gives AsmOnOffValue (``00``/``01``);
  ``01`` LEVEL_ADJUSTMENT gives the level.

- **One slider** in the app drives both values:

  - Position 0 is NC on (NC dual for the dual/single type) with the ASM value set to 0.

  - For the dual/single type, position 1 is NC single.

  - Higher positions turn NC off and set the ASM level to the position, or position − 1 for the
    dual/single type.

- **NcAsmEffect**: ``00`` OFF, ``01`` ON, ``10`` ADJUSTMENT_IN_PROGRESS, ``11``
  ADJUSTMENT_COMPLETION. **AsmId**: ``00`` NORMAL, ``01`` VOICE. **NcSettingValue**: ``00`` OFF,
  ``01`` ON.

Capability ``61``:

.. list-table::
   :header-rows: 1

   * - Type
     - Bytes
   * - ``01``
     - ``61 | 01 | NcSettingType``
   * - ``02``
     - ``61 | 02 | NcAsmSettingType | u8 | AsmSettingType | n | (AsmId | steps) × n``
   * - ``03``
     - ``61 | 03 | AsmSettingType | n | (AsmId | steps) × n``

For LEVEL_ADJUSTMENT the app drops entries where ``steps`` is 0. The u8 in type ``02`` is **NC
step**, the number of NC level steps; it is rejected as out of range when missing or outside 0–255,
and the app never uses the value beyond that check.

Type ``02`` layout, named:
``61 | 02 | NcAsmSettingType | NC step | AsmSettingType | n | (AsmId | steps) × n``.

STATUS: ``63`` / ``65 | type | CommonStatus`` (``00`` enable).

.. _adaptive-sound-control-ncss:

NCSS
----

NcNcssAsmMode ``02`` NcSS is a third mode next to NC and ASM, used by NCASM type ``18`` / SENSE
``07`` (``MODE_NC_NCSS_ASM_…_WITH_TEST_MODE``, function byte ``0x6C``). The app shows it as a mode
button with the literal text "NCSS" and the accessibility label "Noise Canceling", with the NC icon
in the shortcut view. The NC/AMB toggle can include it. The acronym is not expanded anywhere in the
app, and Sony's help guides do not use it, so this document uses the protocol name.

.. _adaptive-sound-control-hardware-verification:

Hardware verification
---------------------

These depend only on headphone firmware. The app never reads or sends the bytes that would tell.
Payloads go in a ``DATA_MDR`` frame (:ref:`transport.md <transport-frame>`).

.. list-table::
   :header-rows: 1

   * - #
     - What to verify
     - Send
     - Outcome → meaning
   * - 1
     - v2 session: what START/END_SETTING do to the applied setting and to user changes
     - ``74 00 00``, then ``78 00 01 01 <entry>`` with an AF from the device's ``71`` reply (e.g.
       AF ``02``: ``02 00 01 01 00 0A``), then press the NC/AMB button; then ``74 00 01``
     - After END the setting stays at the ASC value → session is a bracket only. It returns to the
       pre-START value → firmware restores on END. A button press during the session is ignored or
       answered with ``75 00 01`` → firmware locks or ends the session.
   * - 2
     - v1 START: only a notification sound, or more
     - ``74 01 00 01`` alone, without ``68``
     - Only a sound plays and ``67`` (after ``66 02``) is unchanged → sound only. NC/ASM changes →
       START also applies a setting.
   * - 3
     - SENSE ``72``/``76`` for ASC types
     - ``72 00``, ``72 01``, ``76 00``, ``76 01``
     - No reply or an error → not implemented for ASC. A ``73``/``77`` reply → record its layout.
