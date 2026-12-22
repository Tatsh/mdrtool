.. _adaptive-sound-control-adaptive-sound-control-issue-161:

Adaptive Sound Control (issue #161)
===================================

Unverified against hardware; read from Sound Connect 13.4.0.

Adaptive Sound Control (ASC) is **an app feature**. The phone works out what you are doing and
where you are, then tells the headphones which NC/ASM (and optionally EQ and Speak-to-Chat) setting
to use. The headphones never pick the setting themselves. How the setting is sent depends on the
protocol generation:

- **v2**: the setting goes inside a ``SENSE`` session, as ``SENSE_SET_PARAM`` (``0x78``). It is
  **not** sent as ``NCASM_SET_PARAM`` (``v30/c``, controller
  ``j2objc.application.adaptivesoundcontrol.o``).

- **v1**: the setting is sent as an ordinary ``NCASM_SET_PARAM`` (``0x68``). When the notification
  sound is enabled, ``SENSE_SET_STATUS`` goes first (``u30/a``, controller
  ``…adaptivesoundcontrol.j``).

``…adaptivesoundcontrol.g`` picks the controller from the device's SENSE sender (``v30.c`` or
``u30.a``). For v2, ``a60/l1`` uses ``ADAPTIVE_CONTROL_WITH_PARAMETER_NOTIFICATION`` when the
device supports it (support flag ``c2()``). Otherwise it uses ``ADAPTIVE_CONTROL``. Without SENSE
support it uses no sender (``t30/b``), and ``g`` throws.

A local client has to reproduce the policy itself.

.. _adaptive-sound-control-the-apps-policy:

The app's policy
----------------

``com.sony.songpal.mdr.application.adaptivesoundcontrol`` (Android) and
``com.sony.songpal.mdr.j2objc.application.adaptivesoundcontrol`` (shared logic, base class ``c``).

.. list-table::
   :header-rows: 1

   * - Input
     - Values
     - Source
   * - Activity (``IshinAct``)
     - ``Stay``, ``LStay`` (long stay), ``Walk``, ``Run``, ``Vehicle``, ``None``
     - Sony motion-activity engines (``com.sony.sai.motionactivityphone`` /
       ``…motionactivityheadset``, wired in ``kg/b``), not Google ActivityRecognition
   * - Activity presets in UI
     - ``LongStay``, ``Walking``, ``Running``, ``Vehicle``
     - ``ActivityRecognitionUiTab``
   * - Place (``PlaceType``)
     - ``Unknown``, ``Other``, ``Home``, ``Work``, ``Station``
     - ``com.sony.songpal.contextlib`` (geofence / SCF engine)
   * - Place icon (``PlaceDisplayType``)
     - Home, Office, School, TrainStation, BusStation, Gym, Other
     -
   * - Place switching (``PlaceSwitchingType``)
     - ``Auto``, ``Manual``
     - ``AndroidManualPlaceSwitchingNotificationProxy`` for manual

How a change is applied (base class ``c``):

- **Activity change** (``c.b0`` → ``c.M``): the preset for that activity is applied, but only while
  no place is active (``!W()``). Activity presets carry only NC/ASM, with no EQ or Speak-to-Chat.

- **Entering a place** (``c.a0`` → ``c.K``): the current setting is saved first (``m0``). The place
  preset (``cq.f``) can carry NC/ASM, an EQ preset and Speak-to-Chat on/off.

- **Leaving a place** (``c.c0`` → ``c.L``): the current activity's preset is applied, or the
  setting saved on entry if there is none.

- **Optimization**: with ``ASC_IsOptimizationEnabled`` set, a learned setting can replace the
  preset (``ChangedCause.OPTIMIZATION``; ``c.K``/``L``/``M``).

- **What is sent** (``c.J``): NC/ASM only if ASC's NC/ASM part is enabled (``F()``). EQ only if EQ
  is available (``E()``). Speak-to-Chat only if it is enabled (``H()``). All three also require
  ``c.d.a()`` (below).

- **``c.d.a()``** is "ApplyConditionCheckProxy" (``service/g.h``): true only when no CSR or MTK
  update (firmware, voice guidance, voice assistant) is blocking other functions (``csr.a.f()``,
  ``cm/k.A()``). While an update runs, ASC sends nothing.

- **The notify flag** is set when four things hold: the change came from ASC,
  ``ASC_IsNotificationSoundEnabled`` is set (``application.adaptivesoundcontrol.b.H``), there is
  something to send (``c.A0``), and ``c.d.a()`` passes (``c.G``).

- ``NcAsmConfigurationType`` (the device's NC/ASM model) selects which body is sent.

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

v1 has only ``0x70``, ``0x71`` and ``0x74``. The KMP layer also has heart-rate SENSE types, which
are outside this document.

.. _adaptive-sound-control-v2-messages-ln0-nn0:

v2 messages (``ln0``, ``nn0``)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

**type** (``SenseInquiredType``): ``00`` ADAPTIVE_CONTROL, ``01``
ADAPTIVE_CONTROL_WITH_PARAMETER_NOTIFICATION.

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Class
   * - Get capability
     - ``70 | type``
     - ``ln0/b``
   * - Capability
     - ``71 | type | n (≥1) | SenseApplicableFunction × n`` (length n+3)
     - ``ln0/k``
   * - Start/end session
     - ``74 | type | control``
     - ``ln0/r``
   * - Status notify
     - ``75 | type | control``
     - ``ln0/i`` (parsed; no app consumer found)
   * - Set parameters
     - ``78 | type | notify | n (1–FF) | entry × n``
     - ``ln0/p``
   * - Result (ADAPTIVE_CONTROL)
     - ``79 | 00 | RequestResult``
     - ``ln0/f``
   * - Result with parameters
     - ``79 | 01 | n | (RequestResult | entry) × n``
     - ``ln0/g``, ``nn0/v``
   * - Get EQ ext info
     - ``7A | type | 10``
     - ``ln0/d``
   * - EQ ext info
     - ``7B | type | 10 | EqPresetId | n | u8 × n`` (length n+5)
     - ``ln0/n``, ``vm0/c``

- **control** (``SenseSettingControl``): ``00`` START_SETTING, ``01`` END_SETTING.

- **notify** (``OnOffSettingValue``, inverted): ``00`` on (play the ASC notification), ``01`` off.

- **RequestResult**: ``00`` ACCEPTED, ``01`` DECLINED.

- **EQ ext info**: ``n`` u8 values per EQ preset. The app reads them as the preset's band steps
  (``a60/k1.L1``, ``v30/c.d`` "getEqBandStep", used by ``cq/e.j``). ``EqPresetId`` ``UNSPECIFIED``
  is rejected.

- ``0x72``/``0x73``/``0x76``/``0x77`` have no Java SENSE class. The parser (``v2/table1/c``) falls
  back to the generic ``v2/table1/d`` (any payload of length > 1). The only serializers for these
  opcodes are the KMP heart-rate SENSE types (``vi0/k``, ``q0``, …), so the app defines no
  ADAPTIVE_CONTROL layout for them (see
  :ref:`Hardware verification <adaptive-sound-control-hardware-verification>`).

**entry** = ``SenseApplicableFunction | body`` (``nn0/u``). For ``00``–``08`` the code is the
matching NcAsmInquiredType minus ``0x11``, and the body is that type's ``NCASM_SET_PARAM`` fields
from ValueChangeStatus on (see below), with one exception, ``08``:

.. list-table::
   :header-rows: 1

   * - AF
     - Name
     - Body (bytes)
     - Class
   * - ``00``
     - NC_ON_OFF_AND_ASM_ON_OFF
     - VCS, effect, NC on/off, ASM mode, ASM on/off (5)
     - ``nn0/q``
   * - ``01``
     - NC_MODE_SWITCH_AND_ASM_ON_OFF
     - VCS, effect, NcValue, ASM mode, ASM on/off (5)
     - ``nn0/o``
   * - ``02``
     - NC_ON_OFF_AND_ASM_SEAMLESS
     - VCS, effect, NC on/off, ASM mode, level (5)
     - ``nn0/r``
   * - ``03``
     - NC_MODE_SWITCH_AND_ASM_SEAMLESS
     - VCS, effect, NcValue, ASM mode, level (5)
     - ``nn0/p``
   * - ``04``
     - MODE_NC_ASM_AUTO\_…
     - VCS, effect, NcAsmMode, NcValue, ASM mode, level (6)
     - ``nn0/e``
   * - ``05``
     - MODE_NC_ASM_DUAL_SINGLE\_…
     - VCS, effect, NcAsmMode, NcValue, ASM mode, level (6)
     - ``nn0/d``
   * - ``06``
     - MODE_NC_ASM_DUAL\_…
     - VCS, effect, NcAsmMode, ASM mode, level (5)
     - ``nn0/b``
   * - ``07``
     - MODE_NC_NCSS_ASM_DUAL\_…
     - VCS, effect, NcNcssAsmMode, ASM mode, level (5)
     - ``nn0/f``
   * - ``08``
     - MODE_NC_ASM_DUAL\_…_NA
     - VCS, effect, NcAsmMode, ASM mode, level, **NoiseAdaptiveMode**, NoiseAdaptiveSensitivity (7)
     - ``nn0/c``
   * - ``10``
     - EQ_PRESET_ID
     - EqPresetId (1)
     - ``nn0/a``
   * - ``20``
     - SMART_TALKING_MODE
     - OnOffSettingValue (1, ``00`` = on)
     - ``nn0/s``

``08`` differs from NCASM type ``19``: noise-adaptive is a **NoiseAdaptiveMode** (``00`` ON, ``01``
OFF, ``02`` PAUSED) here, but an NcAsmOnOffValue (``00`` OFF, ``01`` ON) in NCASM. This is by
design, not a decoding slip: the app keeps two separate app-level enums, each bound to its own wire
enum. ``ncasm.NoiseAdaptiveOnOffValue`` maps to ``NcAsmOnOffValue`` and is used for ``19``
(``s20/d``). ``ncasm.NoiseAdaptiveMode`` maps to the SENSE ``NoiseAdaptiveMode`` and is used for
``08`` (``v30/c``). PAUSED exists only in the SENSE enum because only ASC pauses noise-adaptive
(step 2 below).

.. _adaptive-sound-control-what-the-app-sends-v2:

What the app sends (v2)
~~~~~~~~~~~~~~~~~~~~~~~

Main controller (``adaptivesoundcontrol/o``, sender ``v30/c``):

1. **ASC switched on** (``c.Z`` → ``o.k0``): ``74 | type | 00``.

2. **Each activity/place change** (``c.J`` → ``o.w0`` → ``v30/c.g``):
   ``78 | type | notify | n | entries``.

   - The entries are at most one NC/ASM entry for the device's ``NcAsmConfigurationType``, one
     ``10`` EQ entry and one ``20`` Speak-to-Chat entry (``v30/c.b``).

   - The NC/ASM entry always has VCS ``00`` UNDER_CHANGING. Its effect byte comes from
     ``NcAsmSendStatus`` (``v30/c.c``).

   - NcValue AUTO_SINGLE/AUTO_DUAL is sent as ``03`` AUTO (``o.w0``).

   - For ``08``, OFF is sent as ``02`` PAUSED when any activity preset has noise-adaptive ON
     (``c.P``).

3. **ASC switched off** (``c.d0`` → ``o.n0``): ``74 | type | 01`` (``o.I0``). The app then re-reads
   EQ and Speak-to-Chat (``o.J0``) so its UI shows what the headphones now use:

   - EQ (``k10/e.a`` → ``I(false)``): ``52 | t`` and ``56 | t`` for the device's EQ type
     (``a60/k1.H0``/``I0``, ``M0``/``N0``; see :doc:`equalizer.md <equalizer>`).

   - Speak-to-Chat (``b40/a.a``): ``F2 | 0C``, ``F6 | 0C``, ``FA | 0C`` (``a60/k1.R1``, ``Q1``,
     ``P1``; see :doc:`speak-to-chat.md <speak-to-chat>`).

The preset editor follows the same pattern: ``application.adaptivesoundcontrol.t`` sends
START_SETTING in ``onResume`` and END_SETTING in ``onPause``. In between it previews edits as
``78`` with notify ``01`` (``cq/e``, built by ``cq/b``; also ``j4``).

Replies:

- **ADAPTIVE_CONTROL**: ``79 | 00 | result`` only refreshes a timestamp in the NC/ASM state holder
  (``s20/i``, ``s20/q``, ``s20/u``). The app treats what it sent as applied.

- **WITH_PARAMETER_NOTIFICATION**: the app stores what it requested (``c.b.j``) and waits for
  ``79 | 01 | …``. For each of NC/ASM, EQ and Speak-to-Chat: ACCEPTED means the requested value is
  in effect. DECLINED means the value in the returned entry is in effect, and the app shows that
  value (``c.b.h``, ``c.b.f``, ``v30/a.l``).

.. _adaptive-sound-control-v1-messages-em0-u30a:

v1 messages (``em0``, ``u30/a``)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Class
   * - Get capability
     - ``70 | 01``
     - ``em0/z`` (constructor stripped by R8)
   * - Capability
     - ``71 | 01 | SenseTableType`` (``01``–``03`` TYPE1–3)
     - ``em0/n2``
   * - Start
     - ``74 | 01 | 00 | 01``
     - ``em0/n3``

- ``01`` is ``AUTO_NC_ASM``. The third byte is ``CommonStatus`` (``00`` ENABLE). The fourth is
  ``SenseSettingControl`` (``00`` NO_USE, ``01`` START). There is no END.

- **Use** (controller ``j.G0``, on each change): if notify is set, send ``74 01 00 01``.

- Then send NC/ASM as ``68`` (``t30/a.i`` → ``r20/*``), with effect ``10`` unless the preset is
  OFF. Then send EQ and Speak-to-Chat through their own features.

- **ASC switched off** (``j.n0``): if NC/ASM was managed, NC is set back on (slider 0) with effect
  ``11`` (``t30/a.k``).

.. _adaptive-sound-control-ncasm-group-command-table-1:

NCASM group (command table 1)
-----------------------------

.. _adaptive-sound-control-v2-dn0-layouts-in-fn0:

v2 (``dn0``, layouts in ``fn0``)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

GET: ``60`` / ``62`` / ``66 | type`` (``dn0/a``, ``c``, ``b``). STATUS: ``63`` /
``65 | type | EnableDisable`` (``00`` = enabled; ``dn0/w0``, ``r``).

PARAM (``66`` get, ``67`` RET, ``68`` SET, ``69`` NTFY) all use the same layout (``fn0/*`` serve
``z0``/``i0``/``d`` and their subclasses). Lengths include the opcode:

::

   67|68|69 | type | VCS | effect | fields...

.. list-table::
   :header-rows: 1

   * - Type
     - Name
     - Fields after ``effect``
     - Len
     - Layout
   * - ``01``
     - NC_ON_OFF
     - NC on/off
     - 5
     - ``fn0/n``
   * - ``11``
     - NC_ON_OFF_AND_ASM_ON_OFF
     - NC on/off, ASM mode, ASM on/off
     - 7
     - ``fn0/o``
   * - ``12``
     - NC_MODE_SWITCH_AND_ASM_ON_OFF
     - NcValue, ASM mode, ASM on/off
     - 7
     - ``fn0/k``
   * - ``13``
     - NC_ON_OFF_AND_ASM_SEAMLESS
     - NC on/off, ASM mode, level
     - 7
     - ``fn0/p``
   * - ``14``
     - NC_MODE_SWITCH_AND_ASM_SEAMLESS
     - NcValue, ASM mode, level
     - 7
     - ``fn0/l``
   * - ``15``
     - MODE_NC_ASM_AUTO_NC_MODE_SWITCH_AND_ASM_SEAMLESS
     - NcAsmMode, NcValue, ASM mode, level
     - 8
     - ``fn0/i``
   * - ``16``
     - MODE_NC_ASM_DUAL_SINGLE\_…
     - NcAsmMode, NcValue, ASM mode, level
     - 8
     - ``fn0/h``
   * - ``17``
     - MODE_NC_ASM_DUAL\_…
     - NcAsmMode, ASM mode, level
     - 7
     - ``fn0/f``
   * - ``18``
     - MODE_NC_NCSS_ASM_DUAL\_…
     - NcNcssAsmMode, ASM mode, level
     - 7
     - ``fn0/m``
   * - ``19``
     - MODE_NC_ASM_DUAL\_…_NA
     - NcAsmMode, ASM mode, level, noise-adaptive on/off, NoiseAdaptiveSensitivity
     - 9
     - ``fn0/g``
   * - ``21``
     - ASM_ON_OFF
     - ASM mode, ASM on/off
     - 6
     - ``fn0/d``
   * - ``22``
     - ASM_SEAMLESS
     - ASM mode, level
     - 6
     - ``fn0/e``
   * - ``30``
     - NC_AMB_TOGGLE
     - ``68 | 30 | Function`` (no VCS or effect)
     - 3
     - ``fn0/j``

- **``11`` and ``21``** have SET builders (``dn0/l1``, ``a1``). The app's PARAM parsers (``z0``,
  ``i0``, ``d``) do not dispatch them, and their RET/NTFY classes are stubs (``u0``, ``j0``, ``e``,
  ``p``). The app therefore never accepts a ``67``/``69`` of these types.

- **``19``**: its validator checks byte 4 against ``NcNcssAsmMode``, but the getter reads it as
  ``NcAsmMode`` (``fn0/g.c``). A ``02`` there passes validation and then reads as OUT_OF_RANGE; the
  app's own ``19`` messages only carry ``00``/``01`` (``fn0/g.g``).

- **``40`` NC_TEST_MODE** is a STATUS type, not a PARAM type:

  - SET: ``64 | 40 | NcTestModeOperation`` (``00`` start, ``01`` finish; ``dn0/o1``).

  - RET/NTFY: ``63``/``65 | 40 | NcTestModeStatus`` (``00`` in test mode, ``01`` out; ``dn0/y0``,
    ``t``).

- **level** is a u8. The validators do not range-check it. The range comes from the capability
  below.

Capability ``61`` (``dn0/u`` dispatch):

.. list-table::
   :header-rows: 1

   * - Types
     - Bytes
     - Layout
   * - ``01``
     - ``61 | 01``
     - ``dn0/f0``
   * - ``12``
     - ``61 | 12 | n | ASM mode × n``
     - ``fn0/a``
   * - ``13``–``19``, ``22``
     - ``61 | type | n | (ASM mode | min | max | step) × n``
     - ``fn0/b``, ``nm0/b`` (min 0–FE, max 1–FF, step 1–FF)
   * - ``30``
     - ``61 | 30 | Key`` (``system.param.Key``)
     - ``fn0/c``

``11`` and ``21`` have no capability class.

Enums (``v2/table1/ncasm/param``). None of them is inverted:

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

How the app's ``NcAsmSendStatus`` maps to (VCS, effect): UNDER_CHANGE = (``00``, ``01``), CHANGED =
(``01``, ``01``), ON = (``01``, ``01``), OFF = (``01``, ``00``). In v1 the same statuses map to
NcAsmEffect ``10``, ``11``, ``01``, ``00``.

No v2 NCASM layout has a wind-reduction field, and no enum value for one exists in this package.

.. _adaptive-sound-control-v1-em0-bodies-in-gm0:

v1 (``em0``, bodies in ``gm0``)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``68`` SET (``em0/i3``), ``67`` RET (``e2``) and ``69`` NTFY (``y0``) share a layout. The app does
no length checks:

.. list-table::
   :header-rows: 1

   * - Type
     - Bytes
     - Body
   * - ``01`` NOISE_CANCELLING
     - ``68 | 01 | NcSettingType | NcSettingValue``
     - ``gm0/b0``
   * - ``02`` NOISE_CANCELLING_AND_AMBIENT_SOUND_MODE
     - ``68 | 02 | NcAsmEffect | NcAsmSettingType | NC value | AsmSettingType | AsmId | ASM value``
     - ``gm0/z``
   * - ``03`` AMBIENT_SOUND_MODE
     - ``68 | 03 | NcAsmEffect | AsmSettingType | AsmId | ASM value``
     - ``gm0/c``

- **NC value** depends on NcAsmSettingType:

  - ``00`` ON_OFF: NcOnOffValue (``00`` off, ``01`` on).

  - ``02`` DUAL_SINGLE_OFF: NcDualSingleValue (``00`` off, ``01`` single, ``02`` dual).

  - ``01`` LEVEL_ADJUSTMENT: a level.

- **ASM value** depends on AsmSettingType: ``00`` ON_OFF gives AsmOnOffValue (``00``/``01``);
  ``01`` LEVEL_ADJUSTMENT gives the level.

- **One slider** in the app drives both values (``r20/c.E``, ``r20/e.E``):

  - Position 0 is NC on (NC dual for the dual/single type) with the ASM value set to 0 (``r20/c``,
    ``r20/e``).

  - For the dual/single type, position 1 is NC single.

  - Higher positions turn NC off and set the ASM level to the position (``r20/e``), or position − 1
    for the dual/single type (``r20/c``).

- **NcAsmEffect**: ``00`` OFF, ``01`` ON, ``10`` ADJUSTMENT_IN_PROGRESS, ``11``
  ADJUSTMENT_COMPLETION. **AsmId**: ``00`` NORMAL, ``01`` VOICE. **NcSettingValue**: ``00`` OFF,
  ``01`` ON.

Capability ``61`` (``em0/d2``):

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
step**, the number of NC level steps: ``fv/a.m`` stores it with
``DeviceCapabilityTableset1Builder.E``, which rejects it with "NC step is out of range" when
missing or outside 0–255, and ``devicecapability/tableset1/g.toString`` prints it as "NC step".
``g`` has no getter for it, so the app never uses the value beyond that check.

Type ``02`` layout, named:
``61 | 02 | NcAsmSettingType | NC step | AsmSettingType | n | (AsmId | steps) × n``.

STATUS: ``63`` / ``65 | type | CommonStatus`` (``00`` enable; ``em0/f2``, ``z0``).

.. _adaptive-sound-control-ncss:

NCSS
----

``NcNcssAsmMode`` ``02`` NcSS is a third mode next to NC and ASM, used by NCASM type ``18`` / SENSE
``07`` (``FunctionType.MODE_NC_NCSS_ASM_…_WITH_TEST_MODE``, function byte ``0x6C``). The app shows
it as a mode button with the literal text "NCSS" and the accessibility label "Noise Canceling"
(``ASM_Param_NC_Lb``;
``res/layout/nc_mode_nc_ncss_asm_layout_ambient_sound_control_mode_buttons.xml``), with the NC icon
in the shortcut view (``NcAsmShortcutView.NC_SS_LAYOUT``). App-level values:
``NoiseCancellingAsmMode`` ``NcSS_NC`` / ``NcSS_NcSS`` / ``NcSS_ASM`` (persistent IDs 2/3/4). The
NC/AMB toggle can include it (``NcAmbToggleMode.NCSS``, ``ncambtoggle/b``). The acronym is not
expanded anywhere in the app (code, ``strings.xml``, dex strings), and Sony's help guides do not
use it, so this document uses the protocol name.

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
