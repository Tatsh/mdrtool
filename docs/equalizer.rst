.. _equalizer-equalizer-clear-bass-sound-effects-eqebb-group:

Equalizer, Clear Bass, sound effects (EQEBB group)
==================================================

Unverified against hardware; read from Sound Connect 13.4.0.

The equalizer is the ``EQEBB`` group of **command table 1** (``DATA_MDR``, ``0x0C``), in both
protocol versions.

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

There is no SET_STATUS (``0x54``) in this group.

.. _equalizer-inquired-types:

Inquired types
--------------

v2 (the device announces which ones it has as FunctionTypes, and the app queries each one it sees):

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
     - add a QR-code EQ preset (:ref:`below <equalizer-turn-key-eq-qr-code-presets-v2>`)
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
     -
     - ``5B``
     - list / delete added presets
   * - ``40``
     - ULT_BTN_SOUND_EFFECT_ASSIGN
     - ``58``
     - which effects the ULT button cycles through
   * - ``50``
     -
     - ``5A``
     - L/R balance correction on/off (:ref:`below <equalizer-lr-balance-correction-v2>`)
   * - ``51``
     -
     - ``5A``
     - per-band L/R adjustment

The app never sends GET_CAPABILITY for ``32``. FunctionType ``5A`` is LR_BALANCE_CORRECTION, ``5B``
TURN_KEY_EQ_CONTROLLER.

v1: ``01`` PRESET_EQ, ``02`` EBB, ``03`` PRESET_EQ_NONCUSTOMIZABLE. v1 FunctionType: ``51``
PRESET_EQ, ``52`` EBB, ``53`` PRESET_EQ_NONCUSTOMIZABLE.

.. _equalizer-reading-the-eq-v2:

Reading the EQ (v2)
-------------------

The app sends, per supported type, GET_CAPABILITY, then GET_STATUS, GET_PARAM and
GET_EXTENDED_INFO.

.. _equalizer-capability:

Capability
~~~~~~~~~~

::

   50 | type | language        types 00-05, 30-32, 34-36
   50 | type                   types 33, 40

``language`` uses the same byte values ``00``-``10`` as the language table in
:doc:`voice-guidance.md <voice-guidance>`. It selects the language of the preset names the device
returns.

Replies (``51``):

.. list-table::
   :header-rows: 1

   * - Type
     - Payload
   * - ``00`` ``02`` ``04`` ``05``
     - ``51 | type | band count | level steps | preset count | presets...``
   * - ``03``
     - ``51 | 03 | band count | level steps | ULT2 additional step | preset count | presets...``
   * - ``01``
     - ``51 | 01 | min (s8) | max (s8)``
   * - ``31``
     - ``51 | 31 | band count | level steps``
   * - ``30``
     - ``51 | 30 | n | n × SoundEffectType | m | m × ExclusiveFunctionId``
   * - ``33``
     - ``51 | 33 | u8 (unnamed) | level steps | n | n × SoundEffectType``
   * - ``40``
     - ``51 | 40 | min assignable | max assignable`` (min ≤ max)

Capability fields are the band count, level steps, "Ult2AdditionalStep", EBB max/min, and min/max
assignable count. EBB min/max of ``0x80`` (-128) are treated as -127.

Type ``33`` byte 2 is stored but never read; the UI takes the band count from the extended-info
list and labels the bands Bass / Middle / Treble (``Sound_EQ_Bass``, ``_Middle``, ``_Treble``). The
type ``30`` ``ExclusiveFunctionId`` list is stored but never read, so the app ignores it. Only the
type ``33`` param list (below) is used.

Each **preset** entry is

::

   preset id | name length (u8, ≤ 0x80) | name (UTF-8)

The app shows its own localised name for every preset except ``ARTIST_COLLAB*``, whose name comes
from this field.

For type ``00``/``04`` the app treats the EQ as customisable; ``02`` is not; ``04`` and ``05``
enable error codes.

**ULT type B** (``05``) is how the app handles a device listing FunctionType ``5C`` instead of
``53``: customisable, error codes, ULT mode, and every read/write uses type ``05`` instead of
``03``. Its capability has the ``00`` layout (no ULT2 additional step), so the app's ULT2 step is -1
and in ULT_2 it shows Clear Bass as ``min(level - 1, max)``. Band info types ``21``/``22`` are
formatted exactly like ``01``/``02``.

.. _equalizer-band-frequencies-and-clear-bass-extended-info:

Band frequencies and Clear Bass (extended info)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

   5A | type                                    types 00-05, 31, 33
   5B | type | n | n × (info type, value u16 BE)

One entry per band, **in the same order as the levels in the param**. Info type:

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

The band whose entry is ``10 00 01`` is the Clear Bass slider; the others are the frequency bands.

.. _equalizer-status:

Status
~~~~~~

::

   52 | type
   53 | type | EnableDisable                types 00-03, 31
   53 | type | EnableDisable | n | n × PresetEqErrorCodeType     types 04, 05
   53 | 30 | EnableDisable | n | n × (SoundEffectType, EnableDisable)

``EnableDisable`` is inverted: ``00`` enabled, ``01`` disabled. Disabled greys out the EQ screen.
``PresetEqErrorCodeType``: ``00`` CALLING, ``01`` DEMO_MODE, ``02`` LISTENING_MODE, ``FE`` OTHER.

.. _equalizer-param-current-values:

Param (current values)
~~~~~~~~~~~~~~~~~~~~~~

::

   56 | type
   57 | type | preset id | n | n × level                     types 00, 02, 04
   57 | type | preset id | ULT mode | n | n × level          types 03, 05
   57 | 01 | level (s8)
   57 | 31 | n | n × level
   57 | 30 | SoundEffectType
   57 | 33 | SoundEffectType | m | m × ExclusiveFunctionId | k | k × (n | n × level)
   57 | 40 | n | n × (SoundEffectType, CommonStatus)

ULT mode: ``00`` OFF, ``01`` ULT_1, ``02`` ULT_2. For type ``33``, the exclusive-function list may
be non-empty only when the effect is ``FF`` (none). ``ExclusiveFunctionId`` has one value, ``00``
STAMINA: effect ``FF`` with STAMINA in the list is shown as "OFF(STAMINA)" and the effect controls
are disabled. The ``k`` band sets are one per customisable effect; the app uses the set at the
current effect's index. ``CommonStatus``: ``00`` enable, ``01`` disable.

.. _equalizer-level-encoding:

Level encoding
~~~~~~~~~~~~~~

Levels are unsigned bytes ``0 .. steps-1``. The displayed level is ``wire - (steps-1)/2``, so the
range is ``±(steps-1)/2`` with integer division (v1 the same). Example: 11 steps gives ``00``-``0A``
for -5..+5, ``05`` flat. In ULT_2 the app shows Clear Bass as ``min(level + ULT2 additional
step, max)``.

EBB is a signed byte between the capability min and max.

.. _equalizer-selecting-a-preset-v2:

Selecting a preset (v2)
-----------------------

::

   58 | type | preset id | 00                            types 00, 02, 04
   58 | type | preset id | ULT mode | 00                 types 03, 05

The app sends an empty level list; the type is ``04`` if the device has error codes, else ``00`` if
customisable, else ``02``.

.. _equalizer-setting-band-levels-clear-bass-v2:

Setting band levels / Clear Bass (v2)
-------------------------------------

::

   58 | type | preset id | n | n × level                 types 00, 02, 04
   58 | type | preset id | ULT mode | n | n × level      types 03, 05
   58 | 31 | n | n × level                                CUSTOM_EQ
   58 | 01 | level (s8)                                  EBB

``n`` is the band count from the capability, levels in extended-info order (Clear Bass is just one
of these bands). The preset ID is always the device's **current** preset; the app never sends levels
for a preset that is not selected. The edit button is shown for every preset of a customisable EQ
except ``ARTIST_COLLAB*``, so the app can send levels with a fixed preset such as ``01`` ROCK. UI
names: ``A0`` is "Manual" ("Your custom setting based on a preset will be saved."), ``A1``-``A5``
are "Custom" ("You can save a custom setting.").

To write a user slot the app selects it first, waits for the device's notification, then sends the
levels with the same ID 100 ms later: ``58 00 A2 00``, then ``58 00 A2 n levels`` (Find your
Equalizer; "The completed sound balance will be saved to Custom2").

.. _equalizer-sound-effects-and-ult-v2:

Sound effects and ULT (v2)
--------------------------

.. list-table::
   :header-rows: 1

   * - Action
     - Payload
   * - Select effect
     - ``58 | 30 | SoundEffectType``
   * - Select customisable effect
     - ``58 | 33 | SoundEffectType``
   * - Reset its bands
     - ``58 | 34 | SoundEffectType``
   * - Set its bands
     - ``58 | 35 | EnableDisable | SoundEffectType | n | n × level``
   * - ULT button cycle
     - ``58 | 40 | n | n × (SoundEffectType, CommonStatus)``

In ``35`` the ``EnableDisable`` byte is a notify flag (``00`` = notify). Types ``33``-``35`` and
``40`` reject ``FF`` (none) as the effect.

``SoundEffectType``:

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

NTFY_STATUS uses the RET_STATUS layouts with opcode ``55``.

NTFY_PARAM uses the RET_PARAM layouts with opcode ``59`` for types ``00``-``05``, ``01``, ``30``,
``31``, ``40``, plus:

::

   59 | 33 | SoundEffectType | m | m × ExclusiveFunctionId              (no bands)
   59 | 34 | SoundEffectType | n | n × level
   59 | 35 | SoundEffectType | n | n × level
   59 | 36 | SoundEffectType | m | m × ExclusiveFunctionId | n | n × level

.. _equalizer-v1:

v1
--

Same opcodes; type bytes ``01``/``02``/``03`` (above).

.. list-table::
   :header-rows: 1

   * - Message
     - Payload
   * - Get capability
     - ``50 | type | DisplayLanguage`` (always)
   * - Capability, ``01``/``03``
     - ``51 | type | band count | level steps | preset count | presets...``
   * - Capability, ``02``
     - ``51 | 02 | min (s8) | max (s8)``
   * - Get status / param / extended
     - ``52`` / ``56`` / ``5A`` ``| type``
   * - Status / notify
     - ``53`` / ``55`` ``| type | CommonStatus``
   * - Param / notify, ``01``/``03``
     - ``57`` / ``59`` ``| type | preset id | n | n × level``
   * - Param / notify, ``02``
     - ``57`` / ``59`` ``| 02 | level (s8)``
   * - Extended info
     - ``5B | type | n | n × (info type, value u16 BE)``
   * - Set param
     - ``58 | 01 | preset id | n | levels`` or ``58 | 02 | level``

Presets are ``id | len | UTF-8 name`` as in v2 (names longer than ``0x80`` are dropped).
``CommonStatus`` ``00`` enable, ``01`` disable; an out-of-range NTFY_STATUS value is read as enable.
v1 band info types are ``00``/``01``/``02``/``10`` only, ``10 00 01`` = Clear Bass.

- **Select preset**: ``58 | type | preset id | 00`` (type ``01`` customisable or ``03``).

- **Set bands**: ``58 | 01 | FF | n | n × level``: v1 always sends preset ``FF`` (UNSPECIFIED), not
  the edited preset. Gadgetbridge sends the same frame to v1 hardware (``58:01:ff:06:…``).

- Level encoding as v2; v1 has no ULT2 step.

.. _equalizer-turn-key-eq-qr-code-presets-v2:

Turn-key EQ (QR-code presets, v2, inferred)
-------------------------------------------

"Creators' EQ" presets added from a QR code ("Scan the QR code again."). The app enables turn-key
EQ when the device lists FunctionType ``56`` or ``5B``, and turn-key management from the type ``37``
capability, requested only for ``5B``.

.. list-table::
   :header-rows: 1

   * - Message
     - Payload
   * - Add preset
     - ``58 | 32 | n | n × data byte``
   * - Add result
     - ``59 | 32 | TurnKeyEqResult`` (only ``00``-``02`` accepted)
   * - Get capability
     - ``50 | 37 | DisplayLanguage``
   * - Capability
     - ``51 | 37 | n | n × EqPresetId`` (deletable presets)
   * - Get status
     - ``52 | 37``
   * - Status
     - ``53 | 37 | LimitStatus``
   * - Delete preset
     - ``58 | 37 | EqPresetId``
   * - Delete result
     - ``59 | 37 | TurnKeyEqResult``

``data`` is an opaque blob: the app base64-decodes a string and sends the bytes unchanged. In
13.4.0 the only source is a built-in sample,
``AQERUHJlc2V0TmFtZVN0cmluZzcQIAoJCAcGBggHCAkKLWayo53D06ZPFB/8wRUxvA==`` for the artist-collab name
``PresetNameString7``. The confirmation dialog says "You need to reconnect your headphones to add
it."

.. list-table::
   :header-rows: 1

   * - Enum
     - Values
   * - TurnKeyEqResult
     - ``00`` SUCCESS, ``01`` NOT_SUPPORTED, ``02`` JUDGEMENT_FAIL
   * - LimitStatus
     - ``00`` MAX (no free preset slot), ``01`` NOT_MAX, ``FF`` OUT_OF_RANGE

The deletion confirmation from the device comes through the ALERT group (for FunctionType ``5B``).

.. _equalizer-lr-balance-correction-v2:

L/R balance correction (v2, inferred)
-------------------------------------

Enabled for FunctionType ``5A``. UI strings are ``[TBD]`` placeholders in 13.4.0.

.. list-table::
   :header-rows: 1

   * - Message
     - Payload
   * - Get capability
     - ``50 | 51 | DisplayLanguage``
   * - Capability
     - ``51 | 51 | numberOfSteps | lrLevelMin (s8) | lrLevelMax (s8)``
   * - Get status / param
     - ``52 | 50``, ``56 | 50``
   * - Status / notify
     - ``53`` / ``55`` ``| 50 | EnableDisable``
   * - Param / notify
     - ``57`` / ``59`` ``| 50 | EQEBBOnOff``
   * - Set on/off
     - ``58 | 50 | EQEBBOnOff``
   * - Adjustment status notify
     - ``55 | 51 | EnableDisable``
   * - Adjustment notify
     - ``59 | 51 | phase | n | n × (step, value)``
   * - Adjustment set
     - ``58 | 51 | phase | n | n × (step, value)``

The app fetches only type ``50`` and learns type ``51`` from notifications. Messages ``52 51`` and
``56 51`` are never sent.

- ``EQEBBOnOff``: ``00`` ON, ``01`` OFF, ``02`` OFF_NOT_INITIALIZED, ``FF`` OUT_OF_RANGE.

- ``phase``: ``00`` START_LR_ADJUSTMENT, ``01`` SEND_TEMPORAL_LR_ADJUSTMENT_VALUES_FOR_1_BAND,
  ``02`` CANCEL_LR_ADJUSTMENT,
  ``03`` COMPLETE_LR_ADJUSTMENT_AND_SEND_ADJUSTMENT_VALUE_FOR_ALL_BANDS,
  ``04`` SEND_APPLY_LR_ADJUSTMENT_VALUES, ``FF`` OUT_OF_RANGE. START and CANCEL carry ``n = 0``.

- ``step`` is the band, 1-based, low to high: the app plays test tones 1k, 2k, 4k, 8k, 500, 250,
  125 Hz and maps them to steps 4, 5, 6, 7, 3, 2, 1; the app sends ``numberOfSteps`` entries, one
  per band (UI default 7).

- ``value`` is a signed byte sent as ``value & 0xFF``, between ``lrLevelMin`` and ``lrLevelMax``
  (slider bounds, defaults -20/+20 when no capability).

Flow: phase ``00`` → while adjusting, phase ``01`` with the current band or all bands → phase ``03``
with all bands → phase ``04`` with all bands (or phase ``04`` with none); phase ``02`` cancels.

.. _equalizer-preset-ids:

Preset IDs
----------

``EqPresetId`` byte values:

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
``57`` as 10 bytes in the same order.
Models Gadgetbridge drives this way: WH-1000XM2/XM3/XM4/XM5/XM6, WF-1000XM3, WF-1000XM5,
WF-SP800N, WI-SP600N, WH-CH720N, WI-C100, WF-C500, WF-C510, WF-C700N, WF-C710N, LinkBuds, LinkBuds
S, WH-ULT900N. Other models: read the capability and extended info.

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
