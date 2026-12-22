.. _equalizer-equalizer-clear-bass-sound-effects-eqebb-group:

Equalizer, Clear Bass, sound effects (EQEBB group)
==================================================

Unverified against hardware; read from Sound Connect 13.4.0. Code references are the obfuscated
names in that build.

The equalizer is the ``EQEBB`` group of **command table 1** (``DATA_MDR``, ``0x0C``), in both
protocol versions. Message classes: v2 package ``um0`` (data structures ``vm0``), v1 package
``em0`` (data structures ``gm0``). The Kotlin Multiplatform layer has its own serializers (v2
``pi0``, v1 ``ci0``; ``reference/layouts.json``) for EBB, turn-key EQ and L/R balance correction
(below).

.. _equalizer-opcodes-table-1-v1-and-v2:

Opcodes (table 1, v1 and v2)
----------------------------

.. list-table::
   :header-rows: 1

   * - Opcode
     - Name
     - Opcode
     - Name
   * - ``0x50``
     - GET_CAPABILITY
     - ``0x51``
     - RET_CAPABILITY
   * - ``0x52``
     - GET_STATUS
     - ``0x53``
     - RET_STATUS
   * - ``0x55``
     - NTFY_STATUS
     -
     -
   * - ``0x56``
     - GET_PARAM
     - ``0x57``
     - RET_PARAM
   * - ``0x58``
     - **SET_PARAM**
     - ``0x59``
     - NTFY_PARAM
   * - ``0x5A``
     - GET_EXTENDED_INFO
     - ``0x5B``
     - RET_EXTENDED_INFO

There is no SET_STATUS (``0x54``) in this group (``v{1,2}/table1/Command.java``).

.. _equalizer-inquired-types:

Inquired types
--------------

v2 (``v2/table1/eqebb/param/EqEbbInquiredType``; the device announces which ones it has as
``FunctionType``s, ``v2/FunctionType``, and the app queries each one it sees, ``hv/e``):

.. list-table::
   :header-rows: 1

   * - Type
     - Name
     - FunctionType
     - Meaning
   * - ``00``
     - PRESET_EQ
     - ``50`` PRESET_EQ
     - presets + editable bands
   * - ``01``
     - EBB
     - ``51`` EBB
     - single bass level (signed)
   * - ``02``
     - PRESET_EQ_NONCUSTOMIZABLE
     - ``52``
     - presets, bands not editable
   * - ``03``
     - PRESET_EQ_AND_ULT_MODE
     - ``53``
     - presets + bands + ULT mode
   * - ``04``
     - PRESET_EQ_AND_ERRORCODE
     - ``57``
     - as ``00``, status carries "why EQ is unavailable" codes
   * - ``05``
     - PRESET_EQ_AND_ULT_TYPE_B_AND_ERRORCODE
     - ``5C``
     - as ``03``, plus error codes ("ULT type B", below)
   * - ``30``
     - SOUND_EFFECT
     - ``54``
     - pick one ``SoundEffectType``
   * - ``31``
     - CUSTOM_EQ
     - ``55``
     - a separate custom band EQ, no presets
   * - ``32``
     - TURN_KEY_EQ
     - ``56``, ``5B``
     - add a QR-code EQ preset (:ref:`below <equalizer-turn-key-eq-qr-code-presets-v2-kmp>`)
   * - ``33``
     - CUSTOMIZABLE_SOUND_EFFECT_SELECT
     - ``59``
     - sound effects that each carry their own bands
   * - ``34``
     - CUSTOMIZABLE_SOUND_EFFECT_RESET
     -
     - reset one such effect's bands
   * - ``35``
     - CUSTOMIZABLE_SOUND_EFFECT_CUSTOM
     -
     - set one such effect's bands
   * - ``36``
     - CUSTOMIZABLE_SOUND_EFFECT_EXTERNAL_UPDATE
     -
     - notification only
   * - ``37``
     - TurnKeyEQManagement (KMP)
     - ``5B``
     - list / delete added presets
   * - ``40``
     - ULT_BTN_SOUND_EFFECT_ASSIGN
     - ``58``
     - which effects the ULT button cycles through
   * - ``50``
     - LRBalanceCorrection (KMP)
     - ``5A``
     - L/R balance correction on/off (:ref:`below <equalizer-lr-balance-correction-v2-kmp>`)
   * - ``51``
     - LRBalanceCorrectionAdjustment (KMP)
     - ``5A``
     - per-band L/R adjustment

``37``, ``50`` and ``51`` exist only in the KMP serializers (``pi0``; names from their
``toString``, e.g. ``EQEBBGetCapabilityTurnKeyEQManagement``), not in the Java enum. The app never
sends GET_CAPABILITY for ``32``. FunctionType ``5A`` is LR_BALANCE_CORRECTION, ``5B``
TURN_KEY_EQ_CONTROLLER (``v2/FunctionType``).

v1 (``v1/table1/param/EqEbbInquiredType``): ``01`` PRESET_EQ, ``02`` EBB, ``03``
PRESET_EQ_NONCUSTOMIZABLE. v1 ``FunctionType``: ``51`` PRESET_EQ, ``52`` EBB, ``53``
PRESET_EQ_NONCUSTOMIZABLE (``v1/table1/param/FunctionType``).

.. _equalizer-reading-the-eq-v2:

Reading the EQ (v2)
-------------------

The app sends, per supported type, GET_CAPABILITY, then GET_STATUS, GET_PARAM and GET_EXTENDED_INFO
(``hv/e``, ``a60/k1``, ``k10/e``).

.. _equalizer-capability:

Capability
~~~~~~~~~~

::

   50 | type | language        types 00-05, 30-32, 34-36 (um0/b)
   50 | type                   types 33, 40 (um0/a)

``language`` is ``DisplayLanguage`` (same bytes ``00``-``10`` as the language table in
:doc:`voice-guidance.md <voice-guidance>`; ``v2/table1/common/param/DisplayLanguage``). It selects
the language of the preset names the device returns.

Replies (``51``, dispatched by ``um0/u``):

.. list-table::
   :header-rows: 1

   * - Type
     - Payload
     - Class
   * - ``00`` ``02`` ``04`` ``05``
     - ``51 | type | band count | level steps | preset count | presets...``
     - ``um0/y``
   * - ``03``
     - ``51 | 03 | band count | level steps | ULT2 additional step | preset count | presets...``
     - ``um0/z``
   * - ``01``
     - ``51 | 01 | min (s8) | max (s8)``
     - ``um0/x``
   * - ``31``
     - ``51 | 31 | band count | level steps``
     - ``um0/v``
   * - ``30``
     - ``51 | 30 | n | n × SoundEffectType | m | m × ExclusiveFunctionId``
     - ``um0/a0``
   * - ``33``
     - ``51 | 33 | u8 (unnamed) | level steps | n | n × SoundEffectType``
     - ``um0/w``
   * - ``40``
     - ``51 | 40 | min assignable | max assignable`` (min ≤ max)
     - ``um0/b0``

Field names come from ``DeviceCapabilityTableset2Builder`` (``J`` band count, ``M`` level steps,
``Q0`` "Ult2AdditionalStep", ``H``/``I`` EBB max/min, ``R0`` min/max assignable count) as fed by
``hv/a.o``. EBB min/max of ``0x80`` (-128) are treated as -127.

Type ``33`` byte 2 is stored (``hv/a`` → builder ``z`` → ``tableset2/m`` field 2) but
``tableset2/m`` has no getter for it; the UI takes the band count from the extended-info list
(``y00/a.a()``, ``sn/f``) and labels the bands Bass / Middle / Treble (``Sound_EQ_Bass``,
``_Middle``, ``_Treble``). The type ``30`` ``ExclusiveFunctionId`` list is stored in
``tableset2/a1``, which also has no getter: the app ignores it. Only the type ``33`` param list
(below) is used.

Each **preset** entry is

::

   preset id | name length (u8, ≤ 0x80) | name (UTF-8)

(``vm0/e``, string type ``v2/table1/e``). The app shows its own localised name for every preset
except ``ARTIST_COLLAB*``, whose name comes from this field (``view/EqResourceMap``).

For type ``00``/``04`` the app treats the EQ as customisable; ``02`` is not; ``04`` and ``05``
enable error codes (``hv/a.o``, ``tableset2/r``).

**ULT type B** (``05``) is how the app handles a device listing FunctionType ``5C`` instead of
``53`` (``hv/e``): customisable, error codes, ULT mode, and every read/write uses type ``05``
instead of ``03`` (``k10/h.B``, ``a60/k1.J0``, ``k10/e.I``). Its capability has the ``00`` layout
(``um0/y``, no ULT2 additional step), so the app's ULT2 step is -1 (``tableset2/r`` 6-argument
constructor) and in ULT_2 it shows Clear Bass as ``min(level - 1, max)`` (``q0.Le``). Band info
types ``21``/``22`` are formatted exactly like ``01``/``02`` (``EqResourceMap.b``).

.. _equalizer-band-frequencies-and-clear-bass-extended-info:

Band frequencies and Clear Bass (extended info)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

   5A | type                                    (um0/c; types 00-05, 31, 33)
   5B | type | n | n × (info type, value u16 BE)  (um0/d0, entry vm0/b)

One entry per band, **in the same order as the levels in the param**. Info type
(``v2/table1/eqebb/param/EqBandInformationType``):

.. list-table::
   :header-rows: 1

   * - Byte
     - Meaning
     - Value
   * - ``00``
     - NO_INFORMATION
     -
   * - ``01``
     - HZ
     - frequency in Hz
   * - ``02``
     - KHZ
     - frequency in kHz
   * - ``10``
     - SPECIFIC_INFORMATION
     - ``0001`` = **Clear Bass**, ``0000`` = don't care (``SpecificInformationType``)
   * - ``21``
     - HZ_ULT_TYPE_B
     - as ``01``
   * - ``22``
     - KHZ_ULT_TYPE_B
     - as ``02``

Formatting per ``view/EqResourceMap.b``. The band whose entry is ``10 00 01`` is the Clear Bass
slider; the others are the frequency bands (``feature/equalizer/q0.Ke``,
``j2objc/tandem/features/eq/b``).

.. _equalizer-status:

Status
~~~~~~

::

   52 | type                                (um0/e)
   53 | type | EnableDisable                types 00-03, 31 (um0/m0)
   53 | type | EnableDisable | n | n × PresetEqErrorCodeType     types 04, 05 (um0/o0)
   53 | 30 | EnableDisable | n | n × (SoundEffectType, EnableDisable)   (um0/p0)

``EnableDisable`` is inverted: ``00`` enabled, ``01`` disabled. Disabled greys out the EQ screen
(``k10/e``, ``feature/equalizer/q0.Xd``). ``PresetEqErrorCodeType``: ``00`` CALLING, ``01``
DEMO_MODE, ``02`` LISTENING_MODE, ``FE`` OTHER.

.. _equalizer-param-current-values:

Param (current values)
~~~~~~~~~~~~~~~~~~~~~~

::

   56 | type                                                (um0/d)
   57 | type | preset id | n | n × level                     types 00, 02, 04 (um0/i0, vm0/c)
   57 | type | preset id | ULT mode | n | n × level          types 03, 05 (um0/j0, vm0/d)
   57 | 01 | level (s8)                                      (um0/h0)
   57 | 31 | n | n × level                                   (um0/f0, vm0/a)
   57 | 30 | SoundEffectType                                 (um0/k0)
   57 | 33 | SoundEffectType | m | m × ExclusiveFunctionId | k | k × (n | n × level)   (um0/g0)
   57 | 40 | n | n × (SoundEffectType, CommonStatus)         (um0/l0, vm0/g)

ULT mode (``EqUltModeStatus``): ``00`` OFF, ``01`` ULT_1, ``02`` ULT_2. For type ``33``, the
exclusive-function list may be non-empty only when the effect is ``FF`` (none) (``um0/g0.b.o``).
``ExclusiveFunctionId`` has one value, ``00`` STAMINA: effect ``FF`` with STAMINA in the list is
shown as "OFF(STAMINA)" and the effect controls are disabled (``y00/a.f``, ``sn/f``, ``sn/o``,
``SCA_DEVICE_SE_STAMINASOUND``). The ``k`` band sets are one per customisable effect; the app uses
the set at the current effect's index (``y00/a.b``). ``CommonStatus``: ``00`` enable, ``01``
disable (``tandemfamily/mdr/param/CommonStatus``).

.. _equalizer-level-encoding:

Level encoding
~~~~~~~~~~~~~~

Levels are unsigned bytes ``0 .. steps-1``. The displayed level is ``wire - (steps-1)/2``, so the
range is ``±(steps-1)/2`` with integer division (``k10/h.a``, ``.i``, ``.m``; v1 the same in
``j10/c``). Example: 11 steps gives ``00``-``0A`` for -5..+5, ``05`` flat. In ULT_2 the app shows
Clear Bass as ``min(level + ULT2 additional step, max)`` (``feature/equalizer/q0.Le``).

EBB is a signed byte between the capability min and max (``um0/x``, ``um0/h0``).

.. _equalizer-selecting-a-preset-v2:

Selecting a preset (v2)
-----------------------

::

   58 | type | preset id | 00                            types 00, 02, 04 (k10/h.e)
   58 | type | preset id | ULT mode | 00                 types 03, 05 (k10/h.s)

The app sends an empty level list; the type is ``04`` if the device has error codes, else ``00`` if
customisable, else ``02`` (``k10/h.e``). Builders ``um0/w0``, ``um0/x0``.

.. _equalizer-setting-band-levels-clear-bass-v2:

Setting band levels / Clear Bass (v2)
-------------------------------------

::

   58 | type | preset id | n | n × level                 types 00, 02, 04 (k10/h.o, um0/w0)
   58 | type | preset id | ULT mode | n | n × level      types 03, 05 (k10/h.A, um0/x0)
   58 | 31 | n | n × level                                CUSTOM_EQ (x00/b, um0/r0)
   58 | 01 | level (s8)                                  EBB (um0/v0; KMP pi0/e1)

``n`` is the band count from the capability, levels in extended-info order (Clear Bass is just one
of these bands). The preset ID is always the device's **current** preset (``feature/equalizer/l``
``sendEqBandSteps`` → ``k10/h.o``); the app never sends levels for a preset that is not selected.
The edit button is shown for every preset of a customisable EQ except ``ARTIST_COLLAB*``
(``q0.Ne``, ``q0.le``), so the app can send levels with a fixed preset such as ``01`` ROCK. UI
names: ``A0`` is "Manual" ("Your custom setting based on a preset will be saved."), ``A1``-``A5``
are "Custom" ("You can save a custom setting.") (``EQ_Preset_Custom*``,
``EQ_Preset_UserSetting*``).

To write a user slot the app selects it first, waits for the device's notification, then sends the
levels with the same ID 100 ms later: ``58 00 A2 00``, then ``58 00 A2 n levels`` (Find your
Equalizer, ``eqlisteningcomparison/u.N``, ``.U``; "The completed sound balance will be saved to
Custom2", ``FYE_Msg_Save``).

.. _equalizer-sound-effects-and-ult-v2:

Sound effects and ULT (v2)
--------------------------

.. list-table::
   :header-rows: 1

   * - Action
     - Payload
     - Class
   * - Select effect
     - ``58 | 30 | SoundEffectType``
     - ``um0/y0`` (``f40/b``)
   * - Select customisable effect
     - ``58 | 33 | SoundEffectType``
     - ``um0/u0`` (``z00/b.d``)
   * - Reset its bands
     - ``58 | 34 | SoundEffectType``
     - ``um0/t0`` (``z00/b.a``)
   * - Set its bands
     - ``58 | 35 | EnableDisable | SoundEffectType | n | n × level``
     - ``um0/s0`` (``z00/b.e``)
   * - ULT button cycle
     - ``58 | 40 | n | n × (SoundEffectType, CommonStatus)``
     - ``um0/z0`` (``t40/c``, ``k20/b``)

In ``35`` the ``EnableDisable`` is the app's "isNtfyRequired" flag (``00`` = notify) (``z00/b.e``).
Types ``33``-``35`` and ``40`` reject ``FF`` (none) as the effect.

``SoundEffectType`` (``v2/table1/eqebb/param/SoundEffectType``):

.. list-table::
   :header-rows: 1

   * - Byte
     - Name
   * - ``00``
     - SOUND_EFFECT_OFF
   * - ``01``
     - SOUND_EFFECT_ULT
   * - ``02``
     - SOUND_EFFECT_ULT1
   * - ``03``
     - SOUND_EFFECT_ULT2
   * - ``04``
     - SOUND_EFFECT_CUSTOM
   * - ``05``
     - SOUND_EFFECT_FLAT
   * - ``06``
     - SOUND_EFFECT_LIVE
   * - ``FF``
     - SOUND_EFFECT_NONE

.. _equalizer-notifications-v2:

Notifications (v2)
------------------

NTFY_STATUS (``um0/r``) uses the RET_STATUS layouts with opcode ``55`` (``um0/q``, ``um0/s``,
``um0/t``).

NTFY_PARAM (``um0/f``) uses the RET_PARAM layouts with opcode ``59`` for types ``00``-``05``,
``01``, ``30``, ``31``, ``40`` (``um0/m``, ``n``, ``l``, ``o``, ``g``, ``p``), plus:

::

   59 | 33 | SoundEffectType | m | m × ExclusiveFunctionId              (um0/k; no bands)
   59 | 34 | SoundEffectType | n | n × level                           (um0/j)
   59 | 35 | SoundEffectType | n | n × level                           (um0/h)
   59 | 36 | SoundEffectType | m | m × ExclusiveFunctionId | n | n × level   (um0/i)

.. _equalizer-v1:

v1
--

Same opcodes; type bytes ``01``/``02``/``03`` (above). Classes ``em0/l``, ``z1``, ``o``, ``c2``,
``v0``, ``n``, ``b2``, ``u0``, ``f3``, ``m``, ``a2``.

.. list-table::
   :header-rows: 1

   * - Message
     - Payload
     - Class
   * - Get capability
     - ``50 | type | DisplayLanguage`` (always)
     - ``em0/l``
   * - Capability, ``01``/``03``
     - ``51 | type | band count | level steps | preset count | presets...``
     - ``em0/z1.c``
   * - Capability, ``02``
     - ``51 | 02 | min (s8) | max (s8)``
     - ``em0/z1.b``
   * - Get status / param / extended
     - ``52`` / ``56`` / ``5A`` ``| type``
     - ``em0/o``, ``n``, ``m``
   * - Status / notify
     - ``53`` / ``55`` ``| type | CommonStatus``
     - ``em0/c2``, ``v0``
   * - Param / notify, ``01``/``03``
     - ``57`` / ``59`` ``| type | preset id | n | n × level``
     - ``em0/b2``, ``u0``, ``gm0/r``
   * - Param / notify, ``02``
     - ``57`` / ``59`` ``| 02 | level (s8)``
     - ``gm0/m``
   * - Extended info
     - ``5B | type | n | n × (info type, value u16 BE)``
     - ``em0/a2``, ``gm0/q``
   * - Set param
     - ``58 | 01 | preset id | n | levels`` or ``58 | 02 | level``
     - ``em0/f3``

Presets are ``id | len | UTF-8 name`` as in v2 (names longer than ``0x80`` are dropped,
``em0/z1.c``). ``CommonStatus`` ``00`` enable, ``01`` disable; an out-of-range NTFY_STATUS value is
read as enable (``em0/v0``). v1 band info types are ``00``/``01``/``02``/``10`` only, ``10 00 01``
= Clear Bass (``v1/table1/param/EqBandInformationType``, ``SpecificInformationType``).

- **Select preset**: ``58 | type | preset id | 00`` (``j10/c`` line 92; type ``01`` customisable or
  ``03``).

- **Set bands**: ``58 | 01 | FF | n | n × level``: v1 always sends preset ``FF`` (UNSPECIFIED), not
  the edited preset (``j10/c.o``). Gadgetbridge sends the same frame to v1 hardware
  (``58:01:ff:06:…``, ``SonyProtocolImplV1.setEqualizerCustomBands`` and its test).

- Level encoding as v2 (``j10/c.m``); v1 has no ULT2 step (``j10/c.q`` returns 0).

.. _equalizer-turn-key-eq-qr-code-presets-v2-kmp:

Turn-key EQ (QR-code presets, v2, KMP)
--------------------------------------

"Creators' EQ" presets added from a QR code (``EQ_add_*``, ``EQ_error_message_MDR``: "Scan the QR
code again."). The app creates ``V2TurnKeyEqRepository`` when the device lists FunctionType ``56``
or ``5B``, and ``V2TurnKeyEqManagementRepository`` from the type ``37`` capability, requested only
for ``5B`` (``platform/connection/connection/bridge/c``, ``hv/e`` → ``ve0/d.x``,
``kmp/.../v2/eqebb/b``).

.. list-table::
   :header-rows: 1

   * - Message
     - Payload
     - Class
   * - Add preset
     - ``58 | 32 | n | n × data byte``
     - ``pi0/k1``, ``pi0/n1``
   * - Add result
     - ``59 | 32 | TurnKeyEqResult`` (only ``00``-``02`` accepted)
     - ``pi0/a0``, ``pi0/d0``
   * - Get capability
     - ``50 | 37 | DisplayLanguage``
     - ``pi0/e``, ``pi0/f``
   * - Capability
     - ``51 | 37 | n | n × EqPresetId`` (deletable presets)
     - ``pi0/o0``, ``pi0/p0``
   * - Get status
     - ``52 | 37``
     - ``pi0/s``, ``pi0/t``
   * - Status
     - ``53 | 37 | LimitStatus``
     - ``pi0/c1``, ``pi0/d1``
   * - Delete preset
     - ``58 | 37 | EqPresetId``
     - ``pi0/l1``, ``pi0/m1``
   * - Delete result
     - ``59 | 37 | TurnKeyEqResult``
     - ``pi0/b0``, ``pi0/c0``

``data`` is an opaque blob: the app base64-decodes a string and sends the bytes unchanged
(``V2TurnKeyEqRepository.a.c``, ``$sendData$2``). In 13.4.0 the only source is a built-in sample,
``AQERUHJlc2V0TmFtZVN0cmluZzcQIAoJCAcGBggHCAkKLWayo53D06ZPFB/8wRUxvA==`` for the artist-collab name
``PresetNameString7`` (``TurnKeyEqDeepLinkHandler.i``, button ``turnkeyeq_add_preset_button``,
``q0.Ie``). The confirmation dialog says "You need to reconnect your headphones to add it."
(``EQ_add_Confirm``).

.. list-table::
   :header-rows: 1

   * - Enum
     - Values
   * - TurnKeyEqResult
     - ``00`` SUCCESS, ``01`` NOT_SUPPORTED, ``02`` JUDGEMENT_FAIL (UI: "judgementSuccess",
       "notSupportedPresetByMdr", "judgementFail", ``kmp/feature/turnkeyeq/a``)
   * - LimitStatus
     - ``00`` MAX (no free preset slot), ``01`` NOT_MAX, ``FF`` OUT_OF_RANGE

The deletion confirmation from the device comes through the ALERT group
(``V2TurnKeyEqDeletionAlertRepository``, created for ``5B``).

.. _equalizer-lr-balance-correction-v2-kmp:

L/R balance correction (v2, KMP)
--------------------------------

Created for FunctionType ``5A`` (``hv/e`` → ``ve0/d.h``, ``kmp/.../v2/eqebb/b``,
``V2LRBalanceCorrectionRepository``). UI strings are ``[TBD]`` placeholders in 13.4.0 (``LRvb_*``).

.. list-table::
   :header-rows: 1

   * - Message
     - Payload
     - Class
   * - Get capability
     - ``50 | 51 | DisplayLanguage``
     - ``pi0/c``, ``pi0/d``
   * - Capability
     - ``51 | 51 | numberOfSteps | lrLevelMin (s8) | lrLevelMax (s8)``
     - ``pi0/m0``, ``pi0/n0``
   * - Get status / param
     - ``52 | 50``, ``56 | 50``
     - ``pi0/o``, ``r``; ``pi0/i``, ``l``
   * - Status / notify
     - ``53`` / ``55`` ``| 50 | EnableDisable``
     - ``pi0/y0``, ``b1``; ``pi0/g0``, ``j0``
   * - Param / notify
     - ``57`` / ``59`` ``| 50 | EQEBBOnOff``
     - ``pi0/s0``, ``v0``; ``pi0/w``, ``z``
   * - Set on/off
     - ``58 | 50 | EQEBBOnOff``
     - ``pi0/g1``, ``j1``
   * - Adjustment status notify
     - ``55 | 51 | EnableDisable``
     - ``pi0/h0``, ``i0``
   * - Adjustment notify
     - ``59 | 51 | phase | n | n × (step, value)``
     - ``pi0/x``, ``y``
   * - Adjustment set
     - ``58 | 51 | phase | n | n × (step, value)``
     - ``pi0/h1``, ``i1``; entry ``pi0/o1``, ``p1``

The repository fetches only type ``50`` and learns type ``51`` from notifications
(``aVar.d(TABLE1, 89, 81)`` and ``(85, 81)``). A ``52 51`` serializer exists (``pi0/p``, ``q``) and
``56 51`` has a parser only (``pi0/j``, ``k``); neither is sent.

- ``EQEBBOnOff``: ``00`` ON, ``01`` OFF, ``02`` OFF_NOT_INITIALIZED, ``FF`` OUT_OF_RANGE.

- ``phase`` (``EQEBBAdjustmentPhase``): ``00`` START_LR_ADJUSTMENT, ``01``
  SEND_TEMPORAL_LR_ADJUSTMENT_VALUES_FOR_1_BAND, ``02`` CANCEL_LR_ADJUSTMENT, ``03``
  COMPLETE_LR_ADJUSTMENT_AND_SEND_ADJUSTMENT_VALUE_FOR_ALL_BANDS, ``04``
  SEND_APPLY_LR_ADJUSTMENT_VALUES, ``FF`` OUT_OF_RANGE. START and CANCEL carry ``n = 0``.

- ``step`` is the band, 1-based, low to high: the app plays test tones 1k, 2k, 4k, 8k, 500, 250,
  125 Hz and maps them to steps 4, 5, 6, 7, 3, 2, 1
  (``LRBalanceCorrectionAdjustmentViewModel.b1``); the app sends ``numberOfSteps`` entries, one per
  band (UI default 7).

- ``value`` is a signed byte sent as ``value & 0xFF``, between ``lrLevelMin`` and ``lrLevelMax``
  (slider bounds, defaults -20/+20 when no capability, ``lrbalancecorrection/n0``).

Flow (``LRBalanceCorrectionAdjustmentViewModel``): ``Y0`` phase ``00`` → while adjusting, phase
``01`` with the current band (``Q0``) or all bands (``R0``) → ``l0`` phase ``03`` with all bands →
``P0`` phase ``04`` with all bands (``S0``: phase ``04`` with none); ``c0`` sends phase ``02``.

.. _equalizer-preset-ids:

Preset IDs
----------

``EqPresetId`` (v1 ``v1/table1/param/EqPresetId``, v2 ``v2/table1/eqebb/param/EqPresetId``, KMP
``ProtocolEqPresetId``; jadx ``BSON`` constants resolved).

.. list-table::
   :header-rows: 1

   * - Byte
     - Name
     - v1
     - Byte
     - Name
     - v1
   * - ``00``
     - OFF
     - yes
     - ``20``
     - GAMING_EQ
     - no
   * - ``01``
     - ROCK
     - yes
     - ``21``
     - FPS_1
     - no
   * - ``02``
     - POP
     - yes
     - ``22``
     - FPS_2
     - no
   * - ``03``
     - JAZZ
     - yes
     - ``23``
     - FPS_3
     - no
   * - ``04``
     - DANCE
     - yes
     - ``30``
     - HEAVY
     - no
   * - ``05``
     - EDM
     - yes
     - ``31``
     - CLEAR
     - no
   * - ``06``
     - R_AND_B_HIP_HOP
     - yes
     - ``32``
     - HARD
     - no
   * - ``07``
     - ACOUSTIC
     - yes
     - ``33``
     - SOFT
     - no
   * - ``08``-``0F``
     - reserved
     - yes
     - ``A0``
     - CUSTOM
     - yes
   * - ``10``
     - BRIGHT
     - yes
     - ``A1``-``A5``
     - USER_SETTING1-5
     - yes
   * - ``11``
     - EXCITED
     - yes
     - ``B0``-``BB``
     - ARTIST_COLLAB1-12
     - no
   * - ``12``
     - MELLOW
     - yes
     - ``FF``
     - UNSPECIFIED
     - yes
   * - ``13``
     - RELAXED
     - yes
     -
     -
     -
   * - ``14``
     - VOCAL
     - yes
     -
     -
     -
   * - ``15``
     - TREBLE
     - yes
     -
     -
     -
   * - ``16``
     - BASS
     - yes
     -
     -
     -
   * - ``17``
     - SPEECH
     - yes
     -
     -
     -
   * - ``18``-``1F``
     - reserved
     - yes
     -
     -
     -

Which presets a device offers is the list in its capability reply.

.. _equalizer-values-on-gadgetbridge-supported-models:

Values on Gadgetbridge-supported models
---------------------------------------

Gadgetbridge drives these models without reading the capability:
``58 | 01 (v1) or 00 (v2) | preset | 06 | Clear Bass, 400 Hz, 1 kHz, 2.5 kHz, 6.3 kHz, 16 kHz``,
each level ``dB + 10`` for -10..+10 (21 steps), v1 preset ``FF``, v2 preset ``A0``; it reads back
``57`` as 10 bytes in the same order (``SonyProtocolImplV1/V2.setEqualizerCustomBands``,
``handleEqualizer``, ``EqualizerCustomBands``).
Models with ``EqualizerWithCustomBands``: WH-1000XM2/XM3/XM4/XM5/XM6, WF-1000XM3, WF-1000XM5,
WF-SP800N, WI-SP600N, WH-CH720N, WI-C100, WF-C500, WF-C510, WF-C700N, WF-C710N, LinkBuds, LinkBuds
S, WH-ULT900N (``devices/sony/headphones/coordinators``). Other models: read the capability and
extended info.

.. _equalizer-hardware-verification:

Hardware verification
---------------------

All payloads go in a ``DATA_MDR`` (``0x0C``) frame (:doc:`transport.md <transport>`). Read the
result with ``56 | type`` (``57`` reply) or wait for ``59``.

.. list-table::
   :header-rows: 1

   * - What
     - Send
     - Outcome → meaning
   * - Edit on top of a fixed preset (v2)
     - ``58 00 01 00`` (ROCK), then ``58 00 01 n levels`` with one level changed
     - ``59 00 A0 …`` → device moves edits to Manual (``A0``); ``59 00 01 …`` with new levels →
       ROCK itself is modified
   * - User slot persistence
     - ``58 00 A1 00``, ``58 00 A1 n levels``, ``58 00 00 00``, then ``58 00 A1 00`` and ``56 00``
     - ``57 00 A1`` with the sent levels → slot stores them; original levels → not stored
   * - v1 band edit with ``FF``
     - ``58 01 FF n levels``, then ``56 01``
     - preset byte of ``57 01 …`` (``A0`` → switched to CUSTOM; previous ID → kept)
   * - Type ``33`` capability byte 2
     - ``50 33``, then ``5A 33``
     - byte 2 of ``51 33`` equals the entry count of ``5B 33`` → band count; differs → other
       meaning
   * - Frequencies and steps on other models
     - ``50 00 00``, ``5A 00``
     - ``51`` gives band count and steps, ``5B`` the frequencies
