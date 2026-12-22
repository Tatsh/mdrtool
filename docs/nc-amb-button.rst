.. _nc-amb-button-ncamb-button-custom-action-issue-165:

NC/AMB button custom action (issue #165)
========================================

Unverified against hardware; read from Sound Connect 13.4.0.

The app calls this **assignable settings**: choosing what a button or touch gesture does. On
over-ear models the NC/AMB button is one such key. It is in the **SYSTEM** group of **command table
1** (``DATA_MDR``, ``0x0C``).

Inquired types (``SystemInquiredType``): v2 **``0x03``** ``ASSIGNABLE_SETTINGS``, **``0x0E``**
``ASSIGNABLE_SETTINGS_WITH_LIMITATION``; v1 **``0x06``** ``ASSIGNABLE_SETTINGS``.

.. _nc-amb-button-v2-messages:

v2 messages
-----------

Type ``03`` shown; ``0E`` has the same shapes (classes in brackets) except the capability reply.

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Get capability
     - ``F0`` | type
     - ``on0/a``
   * - Capability reply
     - ``F1`` | ``03`` | key count | key × count
     - ``on0/h0`` + ``qn0/c``
   * - Capability reply, ``0E``
     - ``F1`` | ``0E`` | LimitationType | key count | key × count
     - ``on0/i0`` + ``qn0/c``
   * - Get status
     - ``F2`` | type
     - SYSTEM_GET_STATUS
   * - Status reply / notify
     - ``F3`` / ``F5`` | type | count | EnableDisable × count
     - ``on0/g1``, ``on0/z`` [``h1``, ``a0``] + ``qn0/h``
   * - Get presets
     - ``F6`` | type
     - SYSTEM_GET_PARAM
   * - Presets reply / set / notify
     - ``F7`` / ``F8`` / ``F9`` | type | count | preset × count
     - ``on0/w0``, ``on0/u1``, ``on0/n`` [``x0``, ``v1``, ``o``] + ``qn0/g``
   * - Get functions
     - ``FA`` | type
     - ``on0/b``
   * - Functions reply / set / notify
     - ``FB`` / ``FC`` / ``FD`` | type | n | entry × n
     - ``on0/q0``, ``on0/o1``, ``on0/f`` [``r0``, ``p1``, ``g``] + ``pn0/a`` [``pn0/b``], ``qn0/e``

**Capability key** (``qn0/c``, logged by ``tableset2/d`` as "Key / Key Type / Default Preset"):

::

   key (1) | key type (1) | default preset (1) | preset count (1) | preset entry × count
   preset entry (qn0/d):  preset (1) | a (1) | b (1) | fixed × a | selectable × b     (a + b ≥ 1)
   fixed (qn0/a):         action (1) | function (1)
   selectable (qn0/b):    action (1) | function (1) | m (1) | function × m     (m ≥ 1)

The key list order is the order for every ``count``-indexed message: ``rz/h.f`` puts each key's
preset at the key's index in the capability list (``rz/h.s``). A fixed entry is a gesture with one
function; a selectable entry is a gesture whose function the user can pick from the ``m`` listed;
its lone function byte is the **default function**: ``rz/h.n`` collects it and ``rz/h.e`` returns
it, logged as ``getDefaultFunction``. ``rz/h.m`` turns both kinds into action → function-list maps
for the UI.

- **count** is the number of assignable keys (1..255; ``qn0/g`` rejects 0 and requires exactly
  ``count`` bytes to follow); one **preset** per key.

- **EnableDisable** per key: ``00`` enabled, ``01`` disabled.

- **LimitationType**: ``00`` no description, ``01`` voice-assistant presets unusable over LE Audio,
  ``02`` voice-assistant functions under playback control unusable over LE Audio.

- **Functions entry** (``qn0/e``): ``preset (1) | k (1) | (action (1) | function (1)) × k``.
  Entries are matched to keys by **preset**, not position (``rz/e.y``), and the app may send a
  single entry.

.. _nc-amb-button-choosing-the-ncasm-cycle:

Choosing the NC/ASM cycle
~~~~~~~~~~~~~~~~~~~~~~~~~

The cycle is a function, set with SYSTEM_SET_EXT_PARAM. The capability lists the allowed cycles as
a selectable entry under preset ``00`` (or another ambient-sound-control preset). When the user
picks modes, ``dx/o.a`` maps the set of modes to a function and ``dx/e.c`` sends one entry for the
key's preset, with the action whose current function is an NC/ASM cycle (``dx/o.e``):

::

   FC | 03 | 01 | preset | 01 | action | function

.. list-table::
   :header-rows: 1

   * - Modes
     - Function
     - Modes
     - Function
   * - NC, ambient, off
     - ``01``
     - NC, NCSS, off
     - ``52``
   * - NC, ambient
     - ``02``
     - NCSS, ambient, off
     - ``53``
   * - NC, off
     - ``03``
     - NC, NCSS
     - ``54``
   * - ambient, off
     - ``04``
     - NCSS, ambient
     - ``55``
   * - NC, NCSS, ambient, off
     - ``50``
     - NCSS, off
     - ``56``
   * - NC, NCSS, ambient
     - ``51``
     -
     -

(``Function`` ``NC_ASM_OFF``…``ASM_OFF``, ``NC_NCSS_ASM_OFF``…``NCSS_OFF``; NCSS is a mode of
``NcAmbToggleMode``. Which cycles a device accepts is whatever its capability lists.)

**Preset** (what a key does; ``Preset``, also ``ProtocolAssignablePreset`` in the KMP layer):

.. list-table::
   :header-rows: 1

   * - Byte
     - Preset
     - Byte
     - Preset
   * - ``00``
     - ambient sound control (NC/AMB)
     - ``38``
     - Microsoft Teams
   * - ``10``
     - volume control
     - ``39``
     - Google Assistant, classic-BT caution
   * - ``20``
     - playback control
     - ``40``
     - Amazon Alexa, classic-BT caution
   * - ``21``
     - track control
     - ``41``
     - Tencent Xiaowei, classic-BT caution
   * - ``22``
     - playback, voice-assistant limitation
     - ``42``
     - quick access, classic-BT caution
   * - ``30``
     - voice recognition
     - ``43``
     - ambient + quick access, classic-BT caution
   * - ``31``
     - Google Assistant
     - ``44``
     - Xiaowei Q-MSC, classic-BT caution
   * - ``32``
     - Amazon Alexa
     - ``45``
     - ambient sound control (mic)
   * - ``33``
     - Tencent Xiaowei
     - ``46``
     - listening mode + quick access
   * - ``34``
     - MS
     - ``47``
     - ambient sound control + listening mode
   * - ``35``
     - ambient sound control + quick access
     - ``70``
     - chat mix
   * - ``36``
     - quick access
     - ``71``
     - custom 1
   * - ``37``
     - Tencent Xiaowei Q-MSC
     - ``72``
     - custom 2
   * -
     -
     - ``FF``
     - no function

.. _nc-amb-button-key-gesture-and-function-values:

Key, gesture and function values
--------------------------------

From ``tandemfamily/message/mdr/v2/table1/system/param`` (same values as the KMP
``mdr.kmp.tandem.command.v2.table1.system`` enums):

- **Keys** (``Key``): ``00`` left side, ``01`` right side, ``02`` custom, ``03`` C, **``04`` NC/AMB
  key**, ``05`` NC/ambient key.

- **Key type** (``Type``): ``00`` touch sensor, ``01`` button, ``02`` face tap.

- **Gestures** (``Action``): ``00`` single tap, ``01`` double, ``02`` triple, ``03`` repeat, ``10``
  tap and hold, ``11`` double tap and hold, ``21`` long press then activate, ``22`` long press
  during activate.

- **Functions** (``Function``), e.g. ``01``–``04`` and ``50``–``56`` NC/ASM cycles (above), ``10``
  quick attention, ``11`` NC optimizer, ``20`` play/pause, ``21``/``22`` next/previous track,
  ``23``/``24`` volume up/down, ``30`` voice recognition, ``57`` ambient setting, ``70`` mic mute
  (full list in ``reference/commands.json``).

The common NC/AMB-button choices are therefore preset ``00`` (cycle noise cancelling / ambient
sound, cycle set by the functions message) versus ``36`` / ``35`` quick access.

.. _nc-amb-button-v1-messages:

v1 messages
-----------

Type ``06``. ``em0`` classes delegate the body to ``gm0``/``hm0``; app side ``qz/b``.

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Get capability
     - ``F0`` | ``06``
     - ``em0/f0``
   * - Capability reply
     - ``F1`` | ``06`` | key count | key × count
     - ``em0/t2.b`` + ``hm0/c``
   * - Status reply / notify
     - ``F3`` / ``F5`` | ``06`` | count | CommonStatus × count
     - ``em0/w2``, ``em0/j1`` + ``gm0/e``
   * - Presets reply / set / notify
     - ``F7`` / ``F8`` / ``F9`` | ``06`` | count | preset × count
     - ``em0/v2``, ``em0/r3``, ``em0/i1`` + ``gm0/d``

::

   key (hm0/b):           key (1) | key type (1) | default preset (1) | preset count (1) | preset entry × count
   preset entry (hm0/d):  preset (1) | k (1) | (action (1) | function (1)) × k

- The third key byte is the **default preset**: ``devicecapability/tableset1/b.toString`` logs
  ``hm0/b.d()`` as "Default Preset", as ``tableset2/d`` does for v2. Same key-order rule as v2
  (``qz/b.f``, ``qz/b.p``). **CommonStatus**: ``00`` enabled, ``01`` disabled.

- **Empty lists**: ``hm0/b.i`` and ``hm0/d.g`` return a consumed length of 1 when their count byte
  is 0, although such a key is 4 bytes (``key | type | default | 00``) and such a preset entry 2
  bytes (``preset | 00``). The entry itself is discarded (``hm0/b.h``, ``hm0/d.f`` require at least
  one item), but every later entry in that reply is read from the wrong offset. A client parser
  should advance ``4 + Σ(2 + 2k)`` bytes per key and ``2 + 2k`` per preset entry, whatever the
  counts.

- v1 has no selectable functions and no functions message: ``em0/q3``/``u2``/``h1``
  (SYSTEM\_*_EXTENDED_PARAM) accept only type ``05``. The NC/AMB cycle is fixed by the device.

- v1 enums (``tandemfamily/message/mdr/v1/table1/param``), which differ from v2:

  - **Key** (``AssignableSettingsKey``): ``00`` left side, ``01`` right side, ``02`` custom, ``03``
    C (no NC/AMB key value; the app-level ``j2objc/.../assignablesettings/AssignableSettingsKey``
    maps ``NC_AMB_KEY`` and ``NC_AMBIENT_KEY`` to no v1 value, so any other v1 byte becomes
    ``OUT_OF_RANGE`` and the key is dropped).

  - **Key type**: ``00`` touch sensor, ``01`` button.

  - **Preset** (``AssignableSettingsPreset``): ``00`` ambient sound control, ``10`` volume control,
    ``20`` playback control, ``30`` voice recognition, ``31`` Google Assistant, ``32`` Amazon
    Alexa, ``33`` Tencent Xiaowei, ``FF`` no function.

  - **Action**: ``00`` single tap, ``01`` double, ``02`` triple, ``10`` tap and hold, ``11`` double
    tap and hold, ``21`` long press then activate, ``22`` long press during activation.

  - **Function**: ``00`` none, ``01`` NC/ASM/off, ``02`` NC optimizer, ``10`` quick attention,
    ``11``/``12`` volume up/down, ``20`` play/pause, ``21``/``22`` next/previous track, ``30``
    voice recognition, ``31`` get your notification, ``32`` talk to Google Assistant, ``33`` stop
    Google Assistant, ``34`` cancel voice input (``VOICE_INPUT_CANCEL_AA``), ``35`` talk to Tencent
    Xiaowei, ``36`` cancel voice recognition.

.. _nc-amb-button-wh-1000xm4-v1-the-custom-button-is-key-02:

WH-1000XM4 (v1): the CUSTOM button is key ``02``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The WH-1000XM4 speaks v1 (:doc:`models.md <models>`), and its assignable button is the **CUSTOM**
button: the Sony help guide lists "Change the function of the CUSTOM button" among the app's
functions (<https://helpguide.sony.net/mdr/wh1000xm4/v1/en/contents/TP0002752772.html>). The app
titles a one-key device's assignable setting "[CUSTOM]" only for key ``CUSTOM_KEY`` and "[C]" for
every other key (``nv/a.e``, ``feature/assignablesetting/a0.Sd``; strings
``Assignable_Key_Setting_CUSTOM`` "Change function of [CUSTOM] button",
``Assignable_Key_Setting_C``), and ``CUSTOM_KEY`` is v1 byte **``02``**
(``fromAssignableSettingsKeyTableSet1``). The help guide's per-button menu names match these
strings (<https://helpguide.sony.net/mdr/hpc/v1/en/contents/TP0002935904.html>). So on the
WH-1000XM4 the button is key ``02``, key type ``01`` (button), and its preset is set with:

::

   F8 | 06 | count | preset × count        (the CUSTOM key's preset at its index in the capability list)

Gadgetbridge has no WH-1000XM4 CUSTOM-button support (``SonyWH1000XM4Coordinator`` lists no button
capability); its v1 "NC/AMBIENT button" setting is the WH-1000XM3's separate
``D8 | D1 | 02 | mode`` command (``SonyProtocolImplV1.setButtonFunctionNcAmbient``, commit
``0e85d47cc``), not assignable settings.
