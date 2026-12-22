.. _system-settings-system-generalsetting-and-alert-groups:

SYSTEM, GENERAL_SETTING and ALERT groups
========================================

Unverified against hardware; read from Sound Connect 13.4.0. Code references are the obfuscated
names in that build. Framing and tables: :doc:`transport.md <transport>`.

Covered here: every SYSTEM inquired type in v1 table 1, v2 table 1 and v2 table 2 **except** speak
to chat (:doc:`speak-to-chat.md <speak-to-chat>`), assignable settings / NC-AMB button
(:doc:`nc-amb-button.md <nc-amb-button>`) and reset (:doc:`reset-settings.md <reset-settings>`);
plus the GENERAL_SETTING and ALERT groups.

.. _system-settings-conventions:

Conventions
-----------

- Payload notation: ``opcode | field | field``, one byte per field unless a size is given. ``u16``
  is big-endian. "N ×" is a repeated block whose count is the preceding byte.

- **v2 inverted enums** (``mdr/v2/EnableDisable``, ``mdr/v2/OnOffSettingValue``, KMP
  ``ProtocolEnableDisable``, ``ProtocolOnOff``): ``00`` = ENABLE / ON, ``01`` = DISABLE / OFF.
  Written **EnDis** and **OnOff** below. ``CommonStatus`` (``tandemfamily/mdr/param``) is the same:
  ``00`` ENABLE, ``01`` DISABLE.

- v1 on/off values are **not** inverted (``00`` OFF, ``01`` ON) unless stated.

- "Status" = whether the function is currently usable; "param" = the user setting.

- Two code layers implement these messages: the Java ``tandemfamily`` classes (``on0`` = v2 table 1
  SYSTEM, ``go0`` = v2 table 2 SYSTEM, ``em0`` = v1 table 1, ``fm0``/``wm0`` = v1/v2
  GENERAL_SETTING, ``pm0`` = v2 ALERT) and the Kotlin Multiplatform serializers (``gi0`` v1 SYSTEM,
  ``wi0`` v2 table 1 SYSTEM, ``ej0`` v2 table 2 SYSTEM, ``di0``/``qi0`` v1/v2 GENERAL_SETTING,
  ``li0`` v2 ALERT). Several inquired types exist **only in the KMP layer** and are missing from
  the Java ``SystemInquiredType`` enums; they are marked "KMP".

- Lengths given as "exact N" are what the parser enforces (``bArr.length == N`` / ``fj0.a.m(N)``).

SYSTEM opcodes (same numbers in all three tables; v1 names use ``EXTENDED``, v2 table 1 ``EXT``):

.. list-table::
   :header-rows: 1

   * - GET_CAP
     - RET_CAP
     - GET_STATUS
     - RET_STATUS
     - SET_STATUS
     - NTFY_STATUS
     - GET_PARAM
     - RET_PARAM
     - SET_PARAM
     - NTFY_PARAM
     - GET_EXT
     - RET_EXT
     - SET_EXT
     - NTFY_EXT
   * - ``F0``
     - ``F1``
     - ``F2``
     - ``F3``
     - ``F4``
     - ``F5``
     - ``F6``
     - ``F7``
     - ``F8``
     - ``F9``
     - ``FA``
     - ``FB``
     - ``FC``
     - ``FD``

v1 table 1 has no SYSTEM_SET_STATUS (``F4``) (``v1/table1/Command.java``). Every GET is
``opcode | type`` (exact 2), except the GET_CAP of v2 table 2 type ``06`` and the GET_EXT of v2
table 2 type ``0D``.

.. _system-settings-inquired-type-index:

Inquired type index
-------------------

.. _system-settings-v2-table-1-datamdr-0x0c-v2table1systemparamsysteminquiredtype:

v2 table 1 (``DATA_MDR`` ``0x0C``), ``v2/table1/system/param/SystemInquiredType``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Type
     - Name
     - App feature
     - Main classes
   * - ``00``
     - VIBRATOR
     - Call vibration on/off
     - ``on0/x1``,``z0``,``q``,``c0``,``j1``; feature ``h50/a``,``h50/b``
   * - ``01``
     - CONTROL_BY_WEARING (KMP)
     - Pause/play when taken off / put on
     - ``wi0``; ``V2ControlByWearingRepository``
   * - ``02``
     - SMART_TALKING_MODE_TYPE1
     - see speak-to-chat.md
     -
   * - ``03``
     - ASSIGNABLE_SETTINGS
     - see nc-amb-button.md
     -
   * - ``04``
     - VOICE_ASSISTANT_SETTINGS
     - Voice assistant selection
     - ``on0/n0``,``c2``,``d1``,``w``; ``j50/a``,``j50/b``;
       ``V2VoiceAssistantOnlySettingRepository``
   * - ``05``
     - VOICE_ASSISTANT_WAKE_WORD (KMP)
     - "Activate voice assistant with your voice"
     - ``wi0``; ``V2VoiceAssistantWakeWordRepository``
   * - ``06``
     - WEARING_STATUS_DETECTOR
     - Earbud fit test ("find your best earbud tips")
     - ``on0/o0``,``d2``,``h2``,``e1``,``x``,``m1``,``f0``,``u0``,``l``; ``y50/e``;
       ``V2WearingStatusDetectorRepository``
   * - ``07``
     - EARPIECE_SELECTION
     - Earpiece type in use
     - ``on0/k0``,``y1``,``a1``,``r``; ``f10/a``; ``V2EarpieceSelectionRepository``
   * - ``08``
     - CALL_SETTINGS
     - none: parsers only, never requested (below)
     - ``on0/j0``,``f2``,``w1``,``y0``,``p``,``i1``,``b0``,``q1``,``h``
   * - ``09``
     - RESET_SETTINGS
     - see reset-settings.md
     -
   * - ``0A``
     - AUTO_VOLUME
     - Adaptive volume on/off
     - ``on0/x1``,``z0``,``q``,``c0``,``j1``; ``xz/a``,``xz/b``
   * - ``0B``
     - FACE_TAP_TEST_MODE
     - Face tap test
     - ``on0/g2``,``k1``,``d0``,``s``; ``V2FaceTapTestModeRepository``
   * - ``0C``
     - SMART_TALKING_MODE_TYPE2
     - see speak-to-chat.md
     -
   * - ``0D``
     - QUICK_ACCESS
     - Quick Access (Spotify Tap etc.)
     - ``on0/l0``,``z1``,``b1``,``t``,``i``; ``h30/a``,``h30/b``
   * - ``0E``
     - ASSIGNABLE_SETTINGS_WITH_LIMITATION
     - see nc-amb-button.md
     -
   * - ``0F``
     - HEAD_GESTURE_ON_OFF (KMP)
     - Head gestures (nod/shake to answer)
     - ``wi0``; ``V2HeadGestureOnOffRepository``
   * - ``10``
     - HEAD_GESTURE_TRAINING (KMP)
     - Head gesture training
     - ``wi0``; ``V2HeadGestureTrainingRepository``

KMP-only type names are the message names in ``wi0`` (``SystemGetParamControlByWearing`` writes
``F6 01``, ``SystemGetParamVoiceAssistantWakeWord`` ``F6 05``, ``SystemGetParamHeadGestureOnOff``
``F6 0F``, ``SystemGetStatusHeadGestureTraining`` ``F2 10``).

When the app uses each KMP-only type (SYSTEM support functions are ``0xF0`` + type in each table;
byte values from ``v1/table1/param/FunctionType`` and ``v2/FunctionType``, written there as signed
bytes, e.g. ``(byte) -15`` = ``0xF1``):

.. list-table::
   :header-rows: 1

   * - Table / type
     - Support function
     - App action
   * - v1 ``03``
     - CONTROL_BY_WEARING ``0xF3``
     - sends GET_CAP ``F0 03`` (``fv/d``, ``ve0/c.f``); the ``F1 03`` reply creates
       ``V1ControlByWearingRepository`` (``mg0/a``)
   * - v1 ``04``
     - AUTO_POWER_OFF ``0xF4``
     - sends GET_CAP ``F0 04`` (``fv/d``, ``ve0/c.e``); the ``F1 04`` reply creates
       ``V1AutoPowerOffRepository`` (``mg0/a``)
   * - v2 t1 ``01``
     - PLAYBACK_CONTROL_BY_WEARING_REMOVING_HEADPHONE_ON_OFF ``0xF1``
     - no capability; ``V2ControlByWearingRepository`` created at connect (``bridge/c.c``)
   * - v2 t1 ``05``
     - VOICE_ASSISTANT_WAKE_WORD_ON_OFF ``0xF5``
     - no capability; ``V2VoiceAssistantWakeWordRepository`` (``bridge/c.c``)
   * - v2 t1 ``0F``, ``10``
     - HEAD_GESTURE_ON_OFF_TRAINING ``0xFF``
     - no capability; both ``V2HeadGestureOnOffRepository`` and ``V2HeadGestureTrainingRepository``
       (``bridge/c.c``)
   * - v2 t2 ``0B``
     - MIC_ON_OFF_BY_HEADPHONE_OPERATION ``0xF9``
     - sends GET_CAP ``F0 0B`` on table 2 (``hv/e.I0`` → ``ve0/d.v``); the reply creates
       ``V2MicOnOffByHeadphoneOperationRepository`` (``yg0/b``)

.. _system-settings-v2-table-2-datamdrno2-0x0e-v2table2systemparamsysteminquiredtype:

v2 table 2 (``DATA_MDR_NO2`` ``0x0E``), ``v2/table2/system/param/SystemInquiredType``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Type
     - Name
     - App feature
     - Main classes
   * - ``00``
     - WEARING_STATUS_CHECKER
     - Wearing status check
     - ``go0/n1``,``h0``; ``w50/a``
   * - ``01``
     - REPEAT_TAP_TRAINING_MODE
     - Repeat-tap training
     - ``go0/n0``,``f2``,``m1``,``g0``,``x``; ``l30``
   * - ``02``
     - QUICK_ACCESS_EASY_SETTING
     - Quick Access one-step setup
     - ``go0/y1``,``w``; ``j30/a``,``j30/b``
   * - ``03``
     - AUTO_VOLUME_OPTIMIZER
     - none: parsers and a SET builder only, never sent (below)
     - ``go0/r1``,``b1``,``p``,``k1``,``e0``
   * - ``04``
     - AUTO_VOLUME_WITH_LIMITATION
     - Adaptive volume with safe-listening limit
     - ``go0/r1``,``a1``,``o``; ``zz/a``,``zz/b``
   * - ``05``
     - SONY_VOICE_ASSISTANT_SETTING_MTK_TRANSFER_SUPPORT_LANGUAGE_SWITCH
     - Sony voice assistant language
     - ``go0/p0``,``g2``,``i1``,``u0``; ``d40/c``,``d40/e``
   * - ``06``
     - SONY_VOICE_ASSISTANT_COMMAND
     - Sony voice assistant commands / training
     - ``go0/c``,``o0``,``z1``,``y``; ``d40/a``,``d40/b``
   * - ``07``
     - WEARING_DEVICE_INFORMATION
     - Earbud shape for wearing guide
     - ``go0/s0``
   * - ``08``
     - WEARING_POSITION_JUDGMENT_BY_SENSOR
     - Wearing support measurement
     - ``go0/d2``,``c0``; ``u50/a``,``u50/b``
   * - ``09``
     - LINK_AUTO_SWITCH_FOR_SPEAKER
     - Auto switch (speaker side)
     - ``go0/m0``,``x1``,``h1``,``v``,``l1``,``f0``; ``g20/a``,``g20/b``
   * - ``0A``
     - LINK_AUTO_SWITCH_FOR_HEADSETS
     - Auto switch to linked speaker (headset side)
     - ``go0/w1``,``g1``,``u``; ``iz/a``,``iz/b``
   * - ``0B``
     - MIC_ON_OFF_BY_HEADPHONE_OPERATION (KMP)
     - Mic mute by headphone operation
     - ``ej0``; ``V2MicOnOffByHeadphoneOperationRepository``
   * - ``0C``
     - FUNCTION_CHANGE
     - Input source select (speakers)
     - ``go0/j0``,``s1``,``c1``,``q``; ``n10``
   * - ``0D``
     - USB_BROWSER
     - USB file browser/playback
     - ``go0/q0``,``a2``..``c2``,``p1``,``v0``..``y0``,``j``..``m``,``z``..``b0``; ``c50``
   * - ``0E``
     - LIGHTING_MODE
     - Speaker lighting mode
     - ``go0/l0``,``v1``,``f1``,``t``; ``e20``
   * - ``0F``
     - VOICE_ASSISTANT_WITH_SPECIFIC_SETUP_LINK_SUPPORT
     - Voice assistant setup link
     - ``go0/r0``
   * - ``10``
     - LIGHTING_DEFAULT_COLOR_COLOR_TYPE
     - Lighting default colour type
     - ``go0/k0``,``t1``,``d1``,``r``; ``a20``
   * - ``11``
     - LIGHTING_DEFAULT_COLOR_CUSTOM_COLOR
     - Lighting custom RGB colour
     - ``go0/u1``,``e1``,``s``; ``c20``

(``0B`` is absent from the Java enum; ``0x0B`` is only in ``ej0``,
``SystemGetCapabilityMicOnOffByHeadphoneOperation`` writes ``F0 0B``.)

.. _system-settings-v1-table-1-datamdr-0x0c-v1table1paramsysteminquiredtype:

v1 table 1 (``DATA_MDR`` ``0x0C``), ``v1/table1/param/SystemInquiredType``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Type
     - Name
     - App feature
     - Main classes
   * - ``01``
     - VIBRATOR
     - Call vibration
     - ``em0/t2``,``v2``,``r3``,``i1``,``w2``; ``gm0/a1``; ``g50/a``
   * - ``02``
     - POWER_SAVING_MODE
     - Power saving
     - ``em0/t2``,``v2``,``r3``,``i1``; ``gm0/h0``; ``z50/r0.n0``
   * - ``03``
     - CONTROL_BY_WEARING (KMP)
     - Pause when taken off
     - ``gi0``; ``V1ControlByWearingRepository``
   * - ``04``
     - AUTO_POWER_OFF (KMP)
     - Auto power off
     - ``gi0``; ``V1AutoPowerOffRepository``
   * - ``05``
     - SMART_TALKING_MODE
     - see speak-to-chat.md
     -
   * - ``06``
     - ASSIGNABLE_SETTINGS
     - see nc-amb-button.md
     -

v2 auto power off is not in SYSTEM; it is POWER types ``04``/``05`` (KMP ``ti0``), see
:doc:`power-and-common.md <power-and-common>`.

.. _system-settings-v2-table-1-system:

v2 table 1 SYSTEM
-----------------

.. _system-settings-00-vibrator-and-0a-autovolume:

``00`` VIBRATOR and ``0A`` AUTO_VOLUME
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Identical layouts; the Java classes handle both types.

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Ret / ntfy status
     - ``F3``/``F5`` | type | EnDis (exact 3)
     - ``on0/j1``, ``on0/c0``
   * - Ret / set / ntfy param
     - ``F7``/``F8``/``F9`` | type | OnOff (exact 3)
     - ``on0/z0``, ``on0/x1``, ``on0/q``

No capability (``on0/a`` rejects both types). Senders: ``h50/b`` (``x1.i(VIBRATOR, …)``), ``xz/b``
(``x1.i(AUTO_VOLUME, …)``).

.. _system-settings-01-controlbywearing-kmp:

``01`` CONTROL_BY_WEARING (KMP)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Get status / param
     - ``F2`` / ``F6`` | ``01``
     - ``wi0/r0``, ``wi0/d0``
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``01`` | EnDis (exact 3)
     - ``wi0/x3``, ``wi0/z1``
   * - Ret / set / ntfy param
     - ``F7``/``F8``/``F9`` | ``01`` | OnOff (exact 3)
     - ``wi0/j3``, ``wi0/r4``, ``wi0/j1``

No capability message. v1 equivalent: type ``03`` below (different encoding).

.. _system-settings-04-voiceassistantsettings:

``04`` VOICE_ASSISTANT_SETTINGS
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Ret capability
     - ``F1`` | ``04`` | key type | N | N × VoiceAssistant
     - ``on0/n0`` (exact 4 + N), ``wi0/z2``
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``04`` | EnDis
     - ``on0/j1``, ``on0/c0``, ``wi0/h4``, ``wi0/j2``
   * - Ret / set / ntfy param
     - ``F7``/``F8``/``F9`` | ``04`` | VoiceAssistant (exact 3)
     - ``on0/d1``, ``on0/c2``, ``on0/w``; ``pn0/i``; ``wi0/p3``,``x4``,``t1``

- **key type** (``VoiceAssistantKeyType`` / ``ProtocolVoiceAssistantKeyType``): ``00``
  FIXED_BUTTON, ``01`` TOUCH_SENSOR_CONTROL_PANEL, ``02`` ASSIGNABLE_BUTTON, ``03``
  ASSIGNABLE_SENSOR.

- **VoiceAssistant** (``VoiceAssistant`` / ``ProtocolVoiceAssistantSetting``): ``30``
  VOICE_RECOGNITION (phone's assistant), ``31`` GOOGLE_ASSISTANT, ``32`` AMAZON_ALEXA, ``33``
  TENCENT_XIAOWEI, ``34`` SONY_VOICE_ASSISTANT, ``3F`` VOICE_ASSISTANT_ENABLED_IN_OTHER_DEVICE,
  ``FF`` NO_FUNCTION.

.. _system-settings-05-voiceassistantwakeword-kmp:

``05`` VOICE_ASSISTANT_WAKE_WORD (KMP)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``05`` | wake-word status (exact 3)
     - ``wi0/j4``, ``wi0/l2``
   * - Ret / set / ntfy param
     - ``F7``/``F8``/``F9`` | ``05`` | OnOff (exact 3)
     - ``wi0/r3``, ``wi0/z4``, ``wi0/v1``

Wake-word status (``VoiceAssistantWakeWordStatus``): ``00`` ENABLE, ``01`` DISABLE, ``02``
INVISIBLE (hide the setting). The repository also listens to ALERT flexible messages
(``V2VoiceAssistantWakeWordRepository$startObservingNotifications$3``).

.. _system-settings-06-wearingstatusdetector-earpiece-fitting-test:

``06`` WEARING_STATUS_DETECTOR (earpiece fitting test)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Ret capability
     - ``F1`` | ``06`` | detection time | N | N × (series | M | M × size)
     - ``on0/o0``, ``wi0/b3`` + ``wi0/n``
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``06`` | EnDis | mode status | selected earpieces (u8) | mode result (exact
       6)
     - ``on0/m1``, ``on0/f0``, ``pn0/l``; ``wi0/l4``, ``wi0/n2``
   * - Set status (enter/leave mode)
     - ``F4`` | ``06`` | mode status | selected earpieces (u8) (exact 4)
     - ``on0/h2`` (``y50/e``), ``wi0/h5``
   * - Ret / ntfy param (progress)
     - ``F7``/``F9`` | ``06`` | op status | error | selected earpieces | current index | series |
       size (exact 8)
     - ``on0/e1``, ``on0/x``, ``pn0/j``; ``wi0/t3``, ``wi0/x1``
   * - Set param (run one test)
     - ``F8`` | ``06`` | operation | current index (u8) | series | size (exact 6)
     - ``on0/d2`` (``y50/e``), ``wi0/b5``
   * - Get ext param
     - ``FA`` | ``06``
     - ``on0/b``, ``wi0/z``
   * - Ret / ntfy ext param (result)
     - ``FB``/``FD`` | ``06`` | result L | result R | best series L | best series R | best size L |
       best size R (exact 8)
     - ``on0/u0``, ``on0/l``, ``pn0/f``; ``wi0/f3``, ``wi0/h1``

"detection time" is a u8 in **seconds**: ``y50/e.f()`` returns it (``tableset2/r1``, KMP
``detectionTime``) and the fit-test screens animate their progress bar over
``detectionTimeSec * 1000`` ms (``ESAAbsMeasuringViewModel.Z`` → ``ESAAbsMeasuringEarpieceScreen``;
``ESARCFlowUiState.detectionTimeSec``). Enums (``v2/table1/system/param``, same values in KMP
``Protocol*``):

.. list-table::
   :header-rows: 1

   * - Enum
     - Values
   * - EarpieceFittingDetectionModeStatus
     - ``00`` MODE_OUT, ``01`` MODE_IN
   * - EarpieceFittingDetectionModeResultCode
     - ``00`` NO_ERROR, ``01`` FORCEFULLY_CHANGED_FROM_ACC_BY_GENERAL_ERROR
   * - EarpieceFittingDetectionOperation
     - ``00`` DETECTION_START, ``01`` DETECTION_CANCEL, ``02`` DETECTION_START_FORCEFUL
   * - EarpieceFittingDetectionOperationStatus
     - ``00`` NOT_STARTED, ``01`` STARTED, ``02`` COMPLETED_SUCCESSFULLY, ``03``
       COMPLETED_UNSUCCESSFULLY
   * - EarpieceFittingDetectionOperationErrorCode
     - ``00`` NO_ERROR, ``01`` LEFT_CONNECTION, ``02`` RIGHT_CONNECTION, ``03``
       FUNCTION_UNAVAILABLE, ``04`` LEFT_FITTING, ``05`` RIGHT_FITTING, ``06`` BOTH_FITTING, ``07``
       MEASURING
   * - EarpieceFittingDetectionResult
     - ``00`` GOOD, ``01`` POOR
   * - EarpieceSeries
     - ``00`` OTHER, ``01`` POLYURETHANE, ``02`` HYBRID, ``03`` SOFT_FITTING_FOR_LINKBUDS_FIT,
       ``FF`` NOT_DETERMINED
   * - EarpieceSize
     - ``00`` SS, ``01`` S, ``02`` M, ``03`` L, ``04`` LL, ``FF`` NOT_DETERMINED

.. _system-settings-07-earpieceselection:

``07`` EARPIECE_SELECTION
~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Ret capability
     - ``F1`` | ``07`` | N | N × EarpieceSeries
     - ``on0/k0`` (exact 3 + N), ``wi0/x2``
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``07`` | EnDis
     - ``on0/j1``, ``on0/c0``, ``wi0/z3``, ``wi0/b2``
   * - Ret / set / ntfy param
     - ``F7``/``F8``/``F9`` | ``07`` | EarpieceSeries (exact 3)
     - ``on0/a1``, ``on0/y1``, ``on0/r``; ``pn0/h``; ``wi0/l3``,``t4``,``l1``

Neither layer has a SET builder (``on0/y1`` has only a parser, ``wi0/t4`` no writer): the app only
reads it.

.. _system-settings-08-callsettings:

``08`` CALL_SETTINGS
~~~~~~~~~~~~~~~~~~~~

Parsers only. The app never requests this type: support function CALL_SETTINGS (``0xF8``) is not in
the capability fetch (``hv/e``), no Java or KMP class builds a CALL_SETTINGS GET/SET, and no UI
string or native library mentions it. Field names below are the enum names; the meaning of the
unnamed bytes is under :ref:`Hardware verification <system-settings-hardware-verification>`.

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Ret capability
     - ``F1`` | ``08`` | cap A (u8, 2..255) | cap B (u8, 2..255) (exact 4)
     - ``on0/j0`` (no getters)
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``08`` | CommonStatus | setting mode | test sound status | calling status
       (exact 6)
     - ``on0/i1``, ``on0/b0``, ``pn0/k``
   * - Set status
     - ``F4`` | ``08`` | mode operation (exact 3)
     - ``on0/f2``
   * - Ret / set / ntfy param
     - ``F7``/``F8``/``F9`` | ``08`` | OnOff | param A (u8, unchecked) | param B (u8, unchecked)
       (exact 5)
     - ``on0/y0``, ``on0/w1``, ``on0/p``, ``pn0/g``
   * - Set ext param
     - ``FC`` | ``08`` | test sound control (exact 3)
     - ``on0/q1``
   * - Ntfy ext param
     - ``FD`` | ``08`` | test sound ack (exact 3)
     - ``on0/h``

.. list-table::
   :header-rows: 1

   * - Enum
     - Values
   * - CallSettingsSettingModeStatus
     - ``00`` MODE_OUT, ``01`` MODE_IN
   * - CallSettingsModeOperation
     - ``00`` MODE_START, ``01`` MODE_FINISH
   * - CallSettingsTestSoundStatus
     - ``00`` TEST_SOUND_ENABLED, ``01`` TEST_SOUND_DISABLED
   * - CallSettingsCallingStatus
     - ``00`` IN_CALLING, ``01`` OUT_OF_CALLING
   * - CallSettingsTestSoundControl
     - ``00`` START
   * - CallSettingsTestSoundControlAck
     - ``00`` ACK

.. _system-settings-0b-facetaptestmode:

``0B`` FACE_TAP_TEST_MODE
~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``0B`` | test mode status (exact 3)
     - ``on0/k1``, ``on0/d0``; ``wi0/b4``, ``wi0/d2``
   * - Set status
     - ``F4`` | ``0B`` | test mode operation (exact 3)
     - ``on0/g2``, ``wi0/d5`` (sent by ``V2FaceTapTestModeRepository``)
   * - Ntfy param (tap detected)
     - ``F9`` | ``0B`` | key | action (exact 4)
     - ``on0/s``, ``wi0/n1``

.. list-table::
   :header-rows: 1

   * - Enum
     - Values
   * - FaceTapTestModeOperation
     - ``00`` TEST_MODE_START, ``01`` TEST_MODE_FINISH
   * - FaceTapTestModeStatus
     - ``00`` IN_TEST_MODE, ``01`` OUT_OF_TEST_MODE
   * - FaceTapKey
     - ``00`` LEFT_SIDE_KEY, ``01`` RIGHT_SIDE_KEY
   * - FaceTapAction
     - ``00`` DOUBLE_TAP, ``01`` TRIPLE_TAP, ``02`` SINGLE_TAP (``02`` only in KMP
       ``ProtocolFaceTapAction``; Java ``FaceTapAction`` rejects it)

.. _system-settings-0d-quickaccess:

``0D`` QUICK_ACCESS
~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Ret capability
     - ``F1`` | ``0D`` | QA key | key type | N | N × (action | function | M | M × function)
     - ``on0/l0`` → ``system.param.h``/``g``; ``h30/b``
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``0D`` | EnDis
     - ``on0/j1``, ``on0/c0``
   * - Ret / set / ntfy param
     - ``F7``/``F8``/``F9`` | ``0D`` | N | N × function
     - ``on0/b1``, ``on0/z1``, ``on0/t`` (exact 3 + N, N ≥ 1)
   * - Ntfy ext param (triggered)
     - ``FD`` | ``0D`` | triggered function | N | N × (id | type | L | L bytes)
     - ``on0/i``, ``pn0/c`` (≥ 7 bytes, N 1..255)

- Capability per action: action, then the **default** QuickAccessFunction, then the selectable
  functions (``tableset2/t0.toString`` prints "Action", "Default", "[Functions]"; ``h30/b`` builds
  ``g30.b(action, default, selectable list)``, and ``g30/b`` has no getter for the default).

- Param: one function per capability action, in capability order (``h30/a.C``, ``h30/b.c``).

- **QA key** (``QuickAccessKey``): ``00`` L_R_KEY, ``01`` NC_AMB_KEY, ``02``
  FIXED_QUICK_ACCESS_KEY. **key type** (``system.param.Type``): ``00`` TOUCH_SENSOR, ``01`` BUTTON,
  ``02`` FACE_TAP. **action** (``system.param.Action``): ``00`` SINGLE_TAP, ``01`` DOUBLE_TAP,
  ``02`` TRIPLE_TAP, ``03`` REPEAT_TAP, ``10`` SINGLE_TAP_AND_HOLD, ``11`` DOUBLE_TAP_AND_HOLD,
  ``21`` LONG_PRESS_THEN_ACTIVATE, ``22`` LONG_PRESS_DURING_ACTIVATE.

- **function** (``j2objc/tandem/features/quickaccess/QuickAccessFunction``): an open byte. The app
  maps it to a service through ``quickAccessFunctionId`` in the service-spec JSON
  (``sarautoplay/q2``, stored by ``b1``), not a fixed enum. Values in this build (bundled
  ``assets/service_spec_for_debug.json``, constants in ``QuickAccessFunction``, names in
  ``hl0/u``):

.. list-table::
   :header-rows: 1

   * - Byte
     - Name
     - Service
   * - ``00``
     - none (``noFunction``)
     - no function
   * - ``01``
     - SPTF
     - Spotify
   * - ``02``
     - EDL
     - Endel
   * - ``03``
     - AMA_MSC
     - Amazon Music
   * - ``04``
     - XIAO
     - Tencent Xiaowei
   * - ``05``
     - XIMA
     - Ximalaya
   * - ``06``
     - ADBL
     - Amazon Audible
   * - ``07``
     - Q_MSC_DIRECT
     - QQ Music
   * - ``0D``
     - mscbdy (``BSON.CODE``)
     - Music Buddy (``util/w.a``, ``hl0/u``)

Any other byte is a service added to the server-side spec later; the app shows a byte with no spec
entry as ``-`` (``Assignable_Key_Setting_Function_Offline``, ``assignablesetting/h.w``).

- Ext-param items (``h30/a.B``): id (``QuickAccessExtendedParamId``) ``00`` SONG_TITLE, ``01``
  ARTIST_NAME, ``02`` PLAYBACK_STATUS; type (``QuickAccessExtendedParamType``) ``00`` ENUM, ``01``
  RAW_DATA. Title/artist are RAW_DATA UTF-8; PLAYBACK_STATUS is ENUM with L = 1 and a
  ``v1/table1/param/PlaybackStatus`` byte.

- No GET_EXT_PARAM for this type (``on0/b`` rejects it): the ext param is notify-only.

.. _system-settings-0f-headgestureonoff-and-10-headgesturetraining-kmp:

``0F`` HEAD_GESTURE_ON_OFF and ``10`` HEAD_GESTURE_TRAINING (KMP)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Ret / ntfy status, ``0F``
     - ``F3``/``F5`` | ``0F`` | EnDis (exact 3)
     - ``wi0/d4``, ``wi0/f2``
   * - Ret / set / ntfy param, ``0F``
     - ``F7``/``F8``/``F9`` | ``0F`` | OnOff (exact 3)
     - ``wi0/n3``, ``wi0/v4``, ``wi0/p1``
   * - Ret status, ``10``
     - ``F3`` | ``10`` | EnDis (training available) (exact 3)
     - ``wi0/f4``
   * - Ntfy status, ``10``
     - ``F5`` | ``10`` | training status | EnDis (exact 4)
     - ``wi0/h2``
   * - Set status, ``10``
     - ``F4`` | ``10`` | training operation (exact 3)
     - ``wi0/f5``
   * - Ntfy param, ``10`` (gesture seen)
     - ``F9`` | ``10`` | gesture (exact 3)
     - ``wi0/r1``

Training operation (``ProtocolHeadGestureTrainingModeOperation``): ``00`` START, ``01`` FINISH.
Training status (``ProtocolHeadGestureTrainingModeStatus``): ``00`` IN_TEST_MODE, ``01``
OUT_OF_TEST_MODE. Gesture (``ProtocolHeadGestureAction``): ``00`` NOD, ``01`` SWING.

.. _system-settings-v2-table-2-system:

v2 table 2 SYSTEM
-----------------

GET_CAP is ``F0 | type`` (exact 2, ``go0/b``) for types ``01``, ``05``, ``07``, ``09``, ``0C``,
``0D``, ``0E``, ``0F``, ``10``; type ``06`` uses ``go0/c`` (below). GET_PARAM (``go0/g``) accepts
``03``, ``04``, ``05``, ``09``, ``0A``, ``0C``, ``0E``, ``10``, ``11``. GET_STATUS (``go0/h``)
accepts any type.

.. _system-settings-00-wearingstatuschecker:

``00`` WEARING_STATUS_CHECKER
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``00`` | wearing status code (exact 3)
     - ``go0/n1``, ``go0/h0``; ``w50/a``

``WearingStatusCode``: ``00`` NORMAL, ``01`` ILLEGAL, ``02`` LEFT_SIDE_NOT_WEAR, ``03``
RIGHT_SIDE_NOT_WEAR, ``04`` BOTH_NOT_WEAR.

.. _system-settings-01-repeattaptrainingmode:

``01`` REPEAT_TAP_TRAINING_MODE
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Ret capability
     - ``F1`` | ``01`` | N (≥ 1) | N × (Key | key type)
     - ``go0/n0``, ``jo0/b``, ``ho0/a``
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``01`` | training status (exact 3)
     - ``go0/m1``, ``go0/g0``
   * - Set status
     - ``F4`` | ``01`` | training operation (exact 3)
     - ``go0/f2`` (``l30/b``)
   * - Ntfy param
     - ``F9`` | ``01`` | Key | repeat-tap action (exact 4)
     - ``go0/x``

Key = ``v2/table1/system/param/Key`` (``00`` LEFT_SIDE, ``01`` RIGHT_SIDE, ``02`` CUSTOM, ``03`` C,
``04`` NC_AMB_KEY, ``05`` NC_AMBIENT_KEY); key type = ``Type`` (above).
``RepeatTapTrainingModeOperation``: ``00`` START, ``01`` FINISH. ``RepeatTapTrainingModeStatus``:
``00`` IN_TRAINING_MODE, ``01`` OUT_OF_TRAINING_MODE. ``RepeatTapAction``: ``00`` MODE_IN, ``01``
MODE_OUT.

.. _system-settings-02-quickaccesseasysetting:

``02`` QUICK_ACCESS_EASY_SETTING
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Set param
     - ``F8`` | ``02`` | OnOff (GATT) | N | N × Preset | M | M × QA function
     - ``go0/y1`` (``j30/b.a``)
   * - Ntfy param
     - ``F9`` | ``02`` | result (exact 3)
     - ``go0/w``

One call sets GATT on/off, the assignable preset of each key (index = key order of the assignable
capability, ``Preset`` as in nc-amb-button.md), and the Quick Access functions. Result
(``QuickAccessEasySettingResult``): ``00`` OK, ``01`` CANCELED.

.. _system-settings-03-autovolumeoptimizer-and-04-autovolumewithlimitation:

``03`` AUTO_VOLUME_OPTIMIZER and ``04`` AUTO_VOLUME_WITH_LIMITATION
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Ret / ntfy status
     - ``F3``/``F5`` | type | EnDis (exact 3)
     - ``go0/k1``, ``go0/e0``
   * - Set param
     - ``F8`` | type | OnOff (exact 3)
     - ``go0/r1`` (``zz/b``, type ``04`` only)
   * - Ret / ntfy param, ``03``
     - ``F7``/``F9`` | ``03`` | OnOff (exact 3)
     - ``go0/b1``, ``go0/p``
   * - Ret / ntfy param, ``04``
     - ``F7``/``F9`` | ``04`` | OnOff | N | N × limitation
     - ``go0/a1``, ``go0/o``, ``io0/a`` (exact 4 + N)

Limitation (``v2/table2/system/param/LimitationType``): ``00`` IN_SAFE_VOLUME_LIMITATION.

``03`` is dead code in 13.4.0: the ``go0`` parsers and the SET builder ``go0/r1`` accept it, but
support function AUTO_VOLUME_OPTIMIZER (table 2 ``0xF3``) is not in the capability fetch
(``hv/e``), nothing constructs a ``03`` message, and the related fixed alert ``59``
CAUTION_FOR_AUTO_VOLUME_OPTIMIZER_TO_ON has no handler outside the enums. The UI "Adaptive Volume
Control" (``AVC_Title``) is ``04`` or v2 table 1 ``0A``. Which devices report ``0xF3`` is under
:ref:`Hardware verification <system-settings-hardware-verification>`.

.. _system-settings-05-sonyvoiceassistantsettingmtktransfersupportlanguageswitch:

``05`` SONY_VOICE_ASSISTANT_SETTING_MTK_TRANSFER_SUPPORT_LANGUAGE_SWITCH
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Ret capability
     - ``F1`` | ``05`` | numOfFeature | EnDis resumable | EnDis TWS | EnDis background transfer | N
       | N × language (exact 7 + N)
     - ``go0/p0``; ``hv/a`` → ``DeviceCapabilityTableset2Builder.G0/F0`` → ``UpdateCapability``
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``05`` | EnDis
     - ``go0/k1``, ``go0/e0``; ``d40/c``
   * - Set status (enter/leave update mode)
     - ``F4`` | ``05`` | EnDis (exact 3)
     - ``go0/g2`` (``d40/e.c``, answered by ``F5``)
   * - Ret param (current language)
     - ``F7`` | ``05`` | language (exact 3)
     - ``go0/i1``
   * - Get ext param
     - ``FA`` | ``05``
     - ``go0/e``
   * - Ret ext param
     - ``FB`` | ``05`` | required time | L | category ID | L | serial | battery threshold |
       threshold for interrupting | L | unique ID | N | N × (language | L | service ID)
     - ``go0/u0``; ``d40/c``

- numOfFeature is the count of feature flags that follow (3 here). The app never reads it;
  ``go0/p0`` only requires payload length ≥ numOfFeature + 3. The name comes from the KMP UPDT
  capability classes with the same
  ``numOfFeature | resumable | trueWireless | supportBackgroundTransfer`` block (``xi0/b2``
  ``UpdtRetMtkWoDisconnectionCapability``, ``xi0/p1``, ``xi0/j1``; see
  :doc:`firmware-update.md <firmware-update>`).

- Strings are length-prefixed UTF-8 (``mo0/a.b``, ≤ 128 read). Validator: required time 1..128,
  thresholds ≤ 100 (``u0`` log messages), N ≥ 1, every L ≥ 1.

- Names: ``d40/c`` logs RequiredTime / CategoryID / SerialNumber / service list; ``w0.toString``
  (``devicecapability/tableset2``) names BatteryPowerThreshold,
  BatteryPowerThresholdForInterrupting, UniqueIdForDeviceBinding. The data drives a
  firmware-transfer style language download; language switching itself is not a SET_PARAM
  (``go0/q1`` has no case for ``05``).

- Language (``SonyVoiceAssistantLanguage``, = ``MdrLanguage`` byte): ``00`` UNDEFINED, ``01``
  ENGLISH, ``02`` FRENCH, ``03`` GERMAN, ``04`` SPANISH, ``05`` ITALIAN, ``06`` PORTUGUESE, ``07``
  DUTCH, ``08`` SWEDISH, ``09`` FINNISH, ``0A`` RUSSIAN, ``0B`` JAPANESE, ``0D``
  BRAZILIAN_PORTUGUESE, ``0F`` KOREAN, ``10`` TURKISH, ``F0`` CHINESE.

.. _system-settings-06-sonyvoiceassistantcommand:

``06`` SONY_VOICE_ASSISTANT_COMMAND
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Get capability (paged)
     - ``F0`` | ``06`` | offset (u16) (exact 4)
     - ``go0/c.j`` (``hv/e.S0``)
   * - Ret capability
     - ``F1`` | ``06`` | continue flag | L | L bytes
     - ``go0/o0``
   * - Set param (training mode)
     - ``F8`` | ``06`` | OnOff (exact 3)
     - ``go0/z1`` (``d40/b``)
   * - Ntfy param (detection)
     - ``F9`` | ``06`` | OnOff training | detect type | detect ID (exact 5)
     - ``go0/y`` (``d40/a`` → ``c40/h``)

- Paging: the app starts at offset 0 and adds each L (``hv/e.a1``) while the flag
  (``DataContinue``: ``00`` NOT_CONTINUE_DATA, ``01`` HAS_CONTINUE_DATA) says more follows. The
  concatenated bytes are a **ZIP** with one JSON entry (``DeviceCapabilityTableset2Builder.D0``,
  ``c40/g.d``, ``util/b0.b``): ``version`` (1), ``languageID``,
  ``commands[{id, command, isAssistant}]``, ``categories``, ``wakeWords[{id, word}]``.

- Detect type (``SVADetectType``): ``00`` NONE, ``01`` WAKE_WORD, ``02`` COMMAND. Detect ID matches
  a JSON ``id``.

.. _system-settings-07-wearingdeviceinformation:

``07`` WEARING_DEVICE_INFORMATION
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Ret capability
     - ``F1`` | ``07`` | earphone shape | device supporter count (exact 4)
     - ``go0/s0``; ``tableset2/q1.toString``

``EarphoneShape``: ``00`` CANAL_TYPE, ``01`` OPEN_RING_DRIVER. The count is "Num Of Device
Supporter" (``q1.toString``), the number of fitting supporters ("the silicone parts jutting out
like prongs", strings.xml ``WS_Msg2_TalkBack``, ``STRING_COMMON_FittingSupporters``). ``u50/b``
copies it into a private field with no reader; the app instead decides "no fitting supporter" from
the device ID, rewriting support function WEARING_POSITION to
WEARING_POSITION_WITHOUT_FITTING_SUPPORTER for ``03003002`` and ``03003033`` (``hv/f0.c``,
:doc:`models.md <models>`).

.. _system-settings-08-wearingpositionjudgmentbysensor:

``08`` WEARING_POSITION_JUDGMENT_BY_SENSOR
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``08`` | EnDis
     - ``go0/k1``, ``go0/e0``
   * - Set param
     - ``F8`` | ``08`` | ``00`` JUDGMENT_START (exact 3)
     - ``go0/d2`` (``u50/b``)
   * - Ntfy param (result)
     - ``F9`` | ``08`` | op status | N | N × (code | value) left | N × (code | value) right | left
       X,Y,Z (3 × u16) | right X,Y,Z (3 × u16) (exact 16 + 4N)
     - ``go0/c0``; ``u50/a``

Left/right and axis names from the action-log keys of
``HPCWearSupportBasicMeasurementResultAction`` (leftResults, rightResults, leftAxisX…rightAxisZ)
fed by ``wp/j`` → ``xi/f.r4``. With N = 0 the app treats the axes as 0 (``go0/c0.m``).
``WearingPositionOperationStatus``: ``00`` JUDGMENT_COMPLETED_SUCCESSFULLY, ``01``
JUDGMENT_COMPLETED_UNSUCCESSFULLY. Code (``WearingPositionResultCode``): ``00`` NONE, ``01``
UNKNOWN, ``02`` FRONT_AND_BACK, ``03`` UP_AND_DOWN, ``04`` LEFT_AND_RIGHT, ``05`` RIGHT_ANGLE_TILT.
Value (``ResultCodeValue``): ``00`` OK, ``01`` NG.

.. _system-settings-09-linkautoswitchforspeaker:

``09`` LINK_AUTO_SWITCH_FOR_SPEAKER
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Ret capability
     - ``F1`` | ``09`` | speaker identifier (u16) (exact 4)
     - ``go0/m0``; ``tableset2/b0``
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``09`` | EnDis | OnOff stereo-pair | partner speaker identifier (u16) (exact
       6)
     - ``go0/l1``, ``go0/f0``; ``f20/a.toString``
   * - Set param
     - ``F8`` | ``09`` | action (exact 3)
     - ``go0/x1`` (``g20/b``)
   * - Ret / ntfy param
     - ``F7``/``F9`` | ``09`` | N (0..8) | N × BD address (17 ASCII bytes) (exact 3 + 17N)
     - ``go0/h1``, ``go0/v``

Action (``LinkAutoSwitchAction``): ``00`` REGISTER, ``01`` UNREGISTER. BD addresses are the
registered smartphones, as text ``XX:XX:XX:XX:XX:XX``.

.. _system-settings-0a-linkautoswitchforheadsets:

``0A`` LINK_AUTO_SWITCH_FOR_HEADSETS
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``0A`` | EnDis
     - ``go0/k1``, ``go0/e0``
   * - Set param
     - ``F8`` | ``0A`` | OnOff | speaker identifier (u16) (exact 5)
     - ``go0/w1`` (``iz/b``)
   * - Ret / ntfy param
     - ``F7``/``F9`` | ``0A`` | OnOff | speaker identifier (u16) | smartphone BD address (17 ASCII)
       (exact 22)
     - ``go0/g1``, ``go0/u``; ``hz/a.toString``

.. _system-settings-0b-miconoffbyheadphoneoperation-kmp:

``0B`` MIC_ON_OFF_BY_HEADPHONE_OPERATION (KMP)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Ret capability
     - ``F1`` | ``0B`` | key type (exact 3)
     - ``ej0/l``
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``0B`` | EnDis
     - ``ej0/p``, ``ej0/j``
   * - Ret / set / ntfy param
     - ``F7``/``F8``/``F9`` | ``0B`` | OnOff mic on/off by operation | OnOff mic-off sound effect
       (exact 4)
     - ``ej0/n``, ``ej0/r``, ``ej0/h``

Key type (``ProtocolMicOnOffByHeadphoneOperationKeyType``): ``00`` TOUCH_SENSOR, ``01`` BUTTON,
``02`` FACE_TAP.

.. _system-settings-0c-functionchange:

``0C`` FUNCTION_CHANGE
~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Ret capability
     - ``F1`` | ``0C`` | N | N × function (exact 3 + N)
     - ``go0/j0``
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``0C`` | EnDis
     - ``go0/k1``, ``go0/e0``
   * - Ret / set / ntfy param
     - ``F7``/``F8``/``F9`` | ``0C`` | function (exact 3)
     - ``go0/c1``, ``go0/s1`` (``n10/b``), ``go0/q``

``PlaybackFunction``: ``00`` AUDIO_IN, ``01`` USB, ``02`` BT_AUDIO, ``03`` OPTICAL, ``04`` RCA,
``05`` XLR, ``06`` USB_C.

.. _system-settings-0d-usbbrowser:

``0D`` USB_BROWSER
~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Ret capability
     - ``F1`` | ``0D`` | items per transaction (u16)
     - ``go0/q0``; ``tableset2/h1.toString``
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``0D`` | EnDis
     - ``go0/k1``, ``go0/e0``
   * - Set param
     - ``F8`` | ``0D`` | command [| index (u16)] (exact 3, or 5 with index)
     - ``go0/c2``, ``go0/b2`` (``c50/u``)
   * - Ntfy param
     - ``F9`` | ``0D`` | command | request result [| index (u16)] (exact 4 or 6)
     - ``go0/b0``, ``go0/a0``
   * - Get ext param
     - ``FA`` | ``0D`` | info type (exact 3)
     - ``go0/f``
   * - Ret ext param, SIZE
     - ``FB`` | ``0D`` | ``00`` | size (u16) (exact 5)
     - ``go0/y0``
   * - Ret / ntfy ext param, DIRECTORY_STATUS
     - ``FB``/``FD`` | ``0D`` | ``03`` | layer status | directory index (u16) (exact 6)
     - ``go0/w0``, ``go0/k``
   * - Ret / ntfy ext param, CURRENT_DIRECTORY_STATUS
     - ``FB``/``FD`` | ``0D`` | ``04`` | layer status | directory index (u16) | file index (u16)
       (exact 8)
     - ``go0/x0``, ``go0/l``
   * - Set ext param (request items)
     - ``FC`` | ``0D`` | start index (u16) (exact 4)
     - ``go0/p1`` (``c50/u.c``)
   * - Ntfy ext param, items
     - ``FD`` | ``0D`` | ``01``/``02`` | request result | N | N × item
     - ``go0/m``, ``ho0/b``, ``ho0/d``

- Command (``UsbBrowserCommand``): ``00`` BROWSE_DIRECTORIES (no index), ``01`` BROWSE_FILES,
  ``02`` PLAY_ITEM (index needed, ``doNeedIndex``).

- Info type (``UsbInformationType``): ``00`` SIZE, ``01`` DIRECTORY, ``02`` FILE, ``03``
  DIRECTORY_STATUS, ``04`` CURRENT_DIRECTORY_STATUS. GET/RET use ``00``/``03``/``04``; NTFY uses
  ``01``..``04``.

- Item, DIRECTORY: index (u16) \| L \| name (UTF-8). Item, FILE: directory (u16) \| index (u16) \|
  L \| name.

- ``UsbLayerStatus``: ``00`` SOME_ITEM_IS_PLAYING, ``01`` SOME_ITEM_IS_SELECTED, ``02``
  NOT_SELECTED. ``RequestResult``: ``00`` ACCEPTED, ``01`` DECLINED.

- Index field names come from the action-log keys in ``b50/t`` (DIRECTORY_INDEX, FILE_INDEX, SIZE).

.. _system-settings-0e-lightingmode:

``0E`` LIGHTING_MODE
~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Ret capability
     - ``F1`` | ``0E`` | N | N × mode | M | M × exclusive function (exact 4 + N + M)
     - ``go0/l0``
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``0E`` | EnDis
     - ``go0/k1``, ``go0/e0``
   * - Ret / set / ntfy param
     - ``F7``/``F8``/``F9`` | ``0E`` | mode (exact 3)
     - ``go0/f1``, ``go0/v1`` (``e20/b``), ``go0/t``

``LightingMode``: ``00`` LIGHT_OFF, ``01`` DELIGHTFUL, ``02`` RAVE, ``03`` CHILL, ``04`` STROBE,
``05`` GRADATION, ``07`` PARTY_ALL_FLASHING, ``08`` PARTY_RANDOM, ``09`` PARTY_CIRCLE, ``0A`` BEAT,
``0B`` WAVE, ``0C`` MELLOW, ``0D`` HOT, ``0E`` COOL, ``0F`` CUTE, ``10`` FRESH, ``11``
CALM_DAYLIGHT. Exclusive function (``ExclusiveFunctionId``): ``00`` STAMINA.

.. _system-settings-0f-voiceassistantwithspecificsetuplinksupport:

``0F`` VOICE_ASSISTANT_WITH_SPECIFIC_SETUP_LINK_SUPPORT
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Ret capability
     - ``F1`` | ``0F`` | BD address (17 ASCII, ``XX:XX:XX:XX:XX:XX``) (exact 19)
     - ``go0/r0``; ``tableset2/l1.toString``

The address is the one the app hands to the voice-assistant setup link.

.. _system-settings-10-lightingdefaultcolorcolortype-and-11-lightingdefaultcolorcustomcolor:

``10`` LIGHTING_DEFAULT_COLOR_COLOR_TYPE and ``11`` LIGHTING_DEFAULT_COLOR_CUSTOM_COLOR
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Ret capability, ``10``
     - ``F1`` | ``10`` | N | N × colour type (exact 3 + N)
     - ``go0/k0``
   * - Ret / set / ntfy param, ``10``
     - ``F7``/``F8``/``F9`` | ``10`` | colour type (exact 3)
     - ``go0/d1``, ``go0/t1`` (``a20/b``), ``go0/r``
   * - Set param, ``11``
     - ``F8`` | ``11`` | OnOff notify-required | R | G | B (exact 6)
     - ``go0/u1`` (``c20/b``)
   * - Ret / ntfy param, ``11``
     - ``F7``/``F9`` | ``11`` | R | G | B (exact 5)
     - ``go0/e1``, ``go0/s`` (``c20/a``)

``LightingColorType``: ``00`` MULTI_COLOR, ``01`` WHITE, ``02`` CUSTOM_COLOR. The first SET byte is
the app's "ntfyRequired" flag (``c20/b.a``), so ON asks the device to echo an ``F9``.

.. _system-settings-v1-table-1-system:

v1 table 1 SYSTEM
-----------------

GET_CAP / GET_STATUS / GET_PARAM are ``F0``/``F2``/``F6 | type`` (``em0/f0``, ``em0/i0``,
``em0/h0``). For types other than ``05``/``06``, ``em0/w2`` and ``em0/j1`` decode RET/NTFY_STATUS
as one ``CommonStatus`` byte (``gm0/k0``).

.. list-table::
   :header-rows: 1

   * - Type
     - Message
     - Bytes
     - Source
   * - ``01`` VIBRATOR
     - Ret capability
     - ``F1`` | ``01`` | ``00`` ON_OFF
     - ``em0/t2`` inner ``f``
   * - ``01``
     - Ret / ntfy status
     - ``F3``/``F5`` | ``01`` | CommonStatus
     - ``em0/w2``, ``em0/j1`` (``g50/a``)
   * - ``01``
     - Ret / set / ntfy param
     - ``F7``/``F8``/``F9`` | ``01`` | ``00`` ON_OFF | ``00`` OFF / ``01`` ON
     - ``gm0/a1`` via ``em0/v2``, ``r3``, ``i1``
   * - ``02`` POWER_SAVING_MODE
     - Ret capability
     - ``F1`` | ``02`` | ``00`` ON_OFF
     - ``em0/t2`` inner ``c``
   * - ``02``
     - Ret / ntfy status
     - ``F3``/``F5`` | ``02`` | CommonStatus
     - ``em0/w2``, ``em0/j1``
   * - ``02``
     - Ret / set / ntfy param
     - ``F7``/``F8``/``F9`` | ``02`` | ``00`` ON_OFF | ``00`` OFF / ``01`` ON
     - ``gm0/h0``
   * - ``03`` CONTROL_BY_WEARING (KMP)
     - Ret capability
     - ``F1`` | ``03`` | ``00`` ON_OFF (exact 3)
     - ``gi0/x``
   * - ``03``
     - Ret / ntfy status
     - ``F3``/``F5`` | ``03`` | ``00`` ENABLE / ``01`` DISABLE (exact 3)
     - ``gi0/f0``, ``gi0/t``
   * - ``03``
     - Ret / set / ntfy param
     - ``F7``/``F8``/``F9`` | ``03`` | ``00`` ON_OFF | ``00`` OFF / ``01`` ON (exact 4)
     - ``gi0/b0``, ``gi0/j0``, ``gi0/p``
   * - ``04`` AUTO_POWER_OFF (KMP)
     - Ret capability
     - ``F1`` | ``04`` | N | N × element (exact 3 + N)
     - ``gi0/v``
   * - ``04``
     - Ret / ntfy status
     - ``F3``/``F5`` | ``04`` | ``00`` ENABLE / ``01`` DISABLE (exact 3)
     - ``gi0/d0``, ``gi0/r``
   * - ``04``
     - Ret / set / ntfy param
     - ``F7``/``F8``/``F9`` | ``04`` | ``01`` ACTIVE_AND_SELECT_TIME_ID | active element |
       last-selected element (exact 5)
     - ``gi0/z``, ``gi0/h0``, ``gi0/n``

- Enums: ``VibratorSettingType``/``PowerSavingModeSettingType`` ``00`` ON_OFF;
  ``VibratorSettingValue``/ ``PowerSavingModeSettingValue`` ``00`` OFF, ``01`` ON; KMP
  ``v1/ProtocolSettingType`` ``00`` ON_OFF, ``ProtocolSettingValueOnOff`` ``00`` OFF ``01`` ON,
  ``ProtocolStatus`` ``00`` ENABLE ``01`` DISABLE.

- Auto-power-off element (``ProtocolAutoPowerOffElementId``): ``00`` 5 min, ``01`` 30 min, ``02``
  60 min, ``03`` 180 min, ``10`` POWER_OFF_WHEN_REMOVED_FROM_EARS, ``11`` POWER_OFF_DISABLE. (v2's
  POWER-group element adds ``04`` 15 min.)

- Power saving and auto power off are also tabled in :doc:`power-and-common.md <power-and-common>`.

.. _system-settings-v1-vs-v2-summary:

v1 vs v2 summary
~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Feature
     - v1
     - v2
   * - Vibrator
     - type ``01``; param = setting type ``00`` + value, not inverted; status CommonStatus
     - type ``00``; param = one inverted OnOff; status EnDis; no capability
   * - Pause when taken off
     - type ``03``; capability; param 2 bytes, not inverted
     - type ``01``; no capability; param 1 inverted byte
   * - Auto power off
     - SYSTEM type ``04``
     - POWER types ``04``/``05``
   * - Power saving
     - SYSTEM type ``02``
     - none in SYSTEM
   * - Everything else above
     - absent
     - v2 only

.. _system-settings-generalsetting-table-1:

GENERAL_SETTING (table 1)
-------------------------

Device-described generic settings: the device sends a title/summary (raw text, or an "enum name"
the app maps to a localized string) and a boolean or a list; the app draws a generic switch or
list.

.. list-table::
   :header-rows: 1

   * - Opcode
     - Name
   * - ``D0`` / ``D1``
     - GET / RET_CAPABILITY
   * - ``D2`` / ``D3`` / ``D5``
     - GET / RET / NTFY_STATUS
   * - ``D6`` / ``D7`` / ``D8`` / ``D9``
     - GET / RET / SET / NTFY_PARAM (``D9`` is spelled ``GENERAL_SETTING_NTNY_PARAM`` in
       ``Command.java``)

Inquired type (``GsInquiredType``): ``D1`` GENERAL_SETTING1, ``D2`` GENERAL_SETTING2, ``D3``
GENERAL_SETTING3, ``D4`` GENERAL_SETTING4 (v2 only). v1 accepts any type whose high nibble is ``D``
(``isGeneralSettingType``).

.. list-table::
   :header-rows: 1

   * - Message
     - v1 bytes
     - v2 bytes
     - Source (v1 / v2)
   * - Get capability
     - ``D0`` | type | display language
     - same
     - ``fm0/a``, ``di0/b`` / ``wm0/a``, ``qi0/b``
   * - Ret capability, boolean
     - ``D1`` | type | **text** | setting type
     - ``D1`` | type | setting type | **text**
     - ``fm0/f``, ``di0/n`` / ``wm0/i``, ``qi0/n``
   * - Ret capability, list
     - ``D1`` | type | text | setting type | N | N × text
     - ``D1`` | type | setting type | text | N | N × text
     - ``fm0/f``, ``im0/b``, ``di0/p`` / ``wm0/j``, ``qi0/p``, ``qi0/b3``
   * - Get status
     - ``D2`` | type
     - same
     - ``fm0/c`` / ``qi0/f``, ``wm0/c``
   * - Ret / ntfy status
     - ``D3``/``D5`` | type | CommonStatus
     - ``D3``/``D5`` | type | EnDis
     - ``fm0/h``, ``fm0/e`` / ``qi0/v``, ``qi0/l``, ``wm0/n``, ``wm0/g``
   * - Get param
     - ``D6`` | type
     - same
     - ``fm0/b`` / ``qi0/d``
   * - Ret / set / ntfy param, boolean
     - ``D7``/``D8``/``D9`` | type | setting type | value
     - same
     - ``fm0/g``,``i``,``d``, ``im0/a`` / ``wm0/l``, ``wm0/p``, ``qi0/r``,``x``,``h`` (exact 4)
   * - Ret / set / ntfy param, list
     - ``D7``/``D8``/``D9`` | type | setting type | index (0..63)
     - same
     - ``im0/c`` / ``wm0/q``, ``qi0/t``,``z``,``j`` (exact 4)

- **text** = format \| L1 \| title (UTF-8) \| L2 \| summary (UTF-8) (``im0/d``, ``xm0/a``,
  ``qi0/a3``). v1 treats L outside 1..128 as empty. List N is 1..64.

- Capability field order differs by version and is enforced by two independent parsers each: v1
  text first (``fm0/f``, ``di0/n``), v2 setting type first (``wm0/h.b`` reads ``GsSettingType`` at
  byte 2; ``qi0/n``).

- Enums differ by version:

.. list-table::
   :header-rows: 1

   * - Enum
     - v1 (``v1/table1/param/generalsetting``)
     - v2 (``v2/table1/generalsetting/param``)
   * - setting type (``GsSettingType``)
     - ``01`` BOOLEAN, ``02`` LIST
     - ``00`` BOOLEAN, ``01`` LIST
   * - format (``GsStringFormat``)
     - ``01`` RAW_NAME, ``02`` ENUM_NAME
     - ``00`` RAW_NAME, ``01`` ENUM_NAME
   * - boolean value
     - ``CommonOnOffSettingValue`` ``00`` OFF, ``01`` ON
     - ``GsSettingValue`` ``00`` ON, ``01`` OFF

- Display language (``DisplayLanguage`` = ``MdrLanguage``): ``00`` UNDEFINED, ``01`` ENGLISH,
  ``02`` FRENCH, ``03`` GERMAN, ``04`` SPANISH, ``05`` ITALIAN, ``06`` PORTUGUESE, ``07`` DUTCH,
  ``08`` SWEDISH, ``09`` FINNISH, ``0A`` RUSSIAN, ``0B`` JAPANESE, ``0C`` SIMPLIFIED_CHINESE,
  ``0D`` BRAZILIAN_PORTUGUESE, ``0E`` TRADITIONAL_CHINESE, ``0F`` KOREAN, ``10`` TURKISH (KMP
  ``ProtocolDisplayLanguage`` adds ``11`` UKRAINE).

- ENUM_NAME strings the app knows (``feature/generalsetting/resources``): titles
  (``j2objc/cap/GsTitleTitle``) ASSIGNABLE_KEY_SETTING(_FOR_SEPARATED, _NC, _NCAMB, _CUSTOM, _C,
  _FOR_SEPARATED_R), VOICE_GUIDANCE_SETTING, TOUCH_PANEL_SETTING, MULTIPOINT_SETTING,
  FACETAP_SETTING, SELECTABLE_FACETAP_SETTING, SIDETONE_SETTING, TWS_ONE_SIDE_USE_NCASM_SETTING,
  TAP_SENSITIVITY_SETTING; summaries (``GsTitleSummaryResourceMap``)
  MULTIPOINT_SETTING_SUMMARY(_LDAC_AVAILABLE), FACETAP_SETTING_SUMMARY, SIDETONE_SETTING_SUMMARY,
  TWS_ONE_SIDE_USE_NCASM_SETTING_SUMMARY, TAP_SENSITIVITY_SETTING_SUMMARY; list elements
  (``GsElementResource``) ASSIGNABLE_KEY_ELEM\_*, VOICE_GUIDANCE_ELEM\_<language>,
  SELECTABLE_FACETAP_ELEM_HIGH/LOW/OFF, TAP_SENSITIVITY_SETTING_ELEM_HIGH/LOW.

- App use: ``V1GeneralSettingRepository`` / ``V2GeneralSettingRepository`` (subclasses
  ``qg0/a``..``tg0/a``, one per type) fetch status (``D2``→``D3``) then param (``D6``→``D7``) and
  observe ``D5``/``D9``.

.. _system-settings-alert-table-1:

ALERT (table 1)
---------------

Device-initiated dialogs. The device sends NTFY_PARAM; the user's answer goes back as SET_PARAM.

.. _system-settings-v2-v2table1alertparamalertinquiredtype:

v2 (``v2/table1/alert/param/AlertInquiredType``)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Type
     - Name
   * - ``00``
     - FIXED_MESSAGE
   * - ``01``
     - VIBRATOR_ALERT_NOTIFICATION
   * - ``02``
     - FIXED_MESSAGE_WITH_LEFT_RIGHT_SELECTION
   * - ``03``
     - VOICE_ASSISTANT_ALERT_NOTIFICATION
   * - ``04``
     - APP_BECOMES_FOREGROUND
   * - ``05``
     - LE_AUDIO_ALERT_NOTIFICATION
   * - ``06``
     - FLEXIBLE_MESSAGE

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Get status
     - ``92`` | ``03`` or ``05`` (exact 2)
     - ``pm0/a`` (``a60/k1`` asks ``03``)
   * - Ret status, ``03``
     - ``93`` | ``03`` | N | N × voice assistant type
     - ``pm0/k``
   * - Ret / ntfy status, ``05``
     - ``93``/``95`` | ``05`` | OnOff (exact 3)
     - ``pm0/j``, ``pm0/h``
   * - Set status, ``00`` / ``04``
     - ``94`` | ``00`` or ``04`` | ``00`` ENABLE (exact 3)
     - ``pm0/t``, ``pm0/s`` (``lz/a.d``, ``lz/a.b``)
   * - Set status, ``05``
     - ``94`` | ``05`` | confirmation (exact 3)
     - ``pm0/u``
   * - Ntfy param, ``00`` / ``04``
     - ``99`` | type | message | action type (exact 4)
     - ``pm0/d``, ``pm0/c``; ``li0/b``
   * - Ntfy param, ``02``
     - ``99`` | ``02`` | L/R message | default side (exact 4)
     - ``pm0/e``
   * - Ntfy param, ``06``
     - ``99`` | ``06`` | flexible message | N | N × item ID | action type (exact 5 + N)
     - ``pm0/f``; ``li0/d``
   * - Set param, ``00`` / ``04``
     - ``98`` | type | message | action (exact 4)
     - ``pm0/n``, ``pm0/m``; ``li0/f``
   * - Set param, ``02``
     - ``98`` | ``02`` | L/R message | L/R action (exact 4)
     - ``pm0/o``
   * - Set param, ``06``
     - ``98`` | ``06`` | flexible message | action (exact 4)
     - ``pm0/p`` (``lz/a.a``); ``li0/h``
   * - Set param, ``01``
     - ``98`` | ``01`` | ``00`` NO_PATTERN_SPECIFIED (exact 3)
     - ``pm0/q``

``ALERT_GET/RET_CAPABILITY`` (``90``/``91``) exist in v2 ``Command.java`` with no message class (no
KMP ``li0`` class either; ``li0`` has only the fixed/flexible NTFY and SET messages), so the app
never sends ``90`` and drops ``91``. The v1 layout is ``91 | type | AlertVibrationPattern``
(``em0/o1``); whether v2 firmware answers ``90`` is under
:ref:`Hardware verification <system-settings-hardware-verification>`.

.. list-table::
   :header-rows: 1

   * - Enum
     - Values
   * - action type (``AlertActionType``)
     - ``00`` CONFIRMATION_ONLY, ``01`` POSITIVE_NEGATIVE, ``02`` POSITIVE_CONFIRMATION_WITH_REPLY
   * - action (``AlertAction``)
     - ``00`` NEGATIVE, ``01`` POSITIVE
   * - L/R action (``AlertLeftRightAction``)
     - ``00`` NEGATIVE, ``01`` LEFT, ``02`` RIGHT
   * - default side (``DefaultSelectedLeftRightValue``)
     - ``00`` LEFT, ``01`` RIGHT
   * - confirmation (``ConfirmationType``)
     - ``00`` CONFIRMED, ``01`` CONFIRMED_DONT_SHOW_AGAIN
   * - voice assistant type (``alert/param/VoiceAssistantType``)
     - ``00`` GOOGLE_ASSISTANT, ``01`` AMAZON_ALEXA, ``02`` TENCENT_XIAOWEI
   * - L/R message (``AlertMessageTypeWithLeftRightSelection``)
     - ``00``/``01`` CAUTION_FOR_CHANGE_VOICE_ASSISTANT_ASSIGNABLE_BUTTON/_SENSOR, ``02``/``03``
       …_WITHOUT_REBOOT_ASSIGNABLE_BUTTON/_SENSOR, ``04``/``05``
       …_WITH_SVA_ASSIGNABLE_BUTTON/_SENSOR
   * - item ID (``FlexibleMessageItemId``)
     - ``00`` EQUALIZER, ``01`` DSEE, ``02`` SPEAK_TO_CHAT, ``03`` AUTO_VOLUME_CONTROL, ``04``
       ACTIVATE_VOICE_ASSISTANT_WITH_YOUR_VOICE, ``05`` GATT, ``06`` LDAC, ``07``
       SOUND_QUALITY_PRIOR, ``08`` GOOGLE_ASSISTANT, ``09`` VOICE_ASSISTANT, ``0A`` FW_UPDATE,
       ``0B`` MULTI_POINT, ``0C`` VOICE_ASSISTANT_WAKE_WORD, ``0D`` BGM_MODE, ``0E``
       BATTERY_SAFE_MODE, ``0F`` HEAD_TRACKING, ``10`` LE_AUDIO, ``11`` IMMERSIVE_AUDIO, ``12``
       LINK_AUTO_SWITCHING, ``13`` AUTO_PLAY_PARTIAL_FUNCTION, ``14`` NOISE_CANCELLING, ``15``
       SOUND_AR, ``16`` VOICE_UI, ``17`` QUICK_ACCESS, ``18`` CONNECTION_MODE, ``19`` AUTO_PLAY,
       ``1A`` AURACAST_RECEIVER_ASSIST (KMP only)

Flexible message (``AlertFlexibleMessageType``): ``00``
BATTERY_CONSUMPTION_INCREASE_DUE_TO_SIMULTANEOUS_3_SETTINGS, ``01``
CAUTION_FOR_FEATURES_EXCLUSIVE_TO_MULTI_POINT, ``02`` …_TO_VOICE_ASSISTANT, ``03`` …_TO_GATT,
``04`` …_TO_GATT_WITHOUT_REBOOT, ``05`` …_TO_GATT_NO_RIGHT_SIDE_LIMITATION, ``06``
…_TO_GATT_WITHOUT_REBOOT_NO_RIGHT_SIDE_LIMITATION, ``07``
BATTERY_CONSUMPTION\_…_3_SETTINGS_REPLY_CONFIRMATION, ``08`` …_TO_BGM_MODE, ``09`` …_TO_EQ, ``0A``
CAUTION_FOR_FUNCTIONS_THAT_ARE_EXCLUSIVE_WITH_BT_STANDBY_OFF, ``0B``
BATTERY_CONSUMPTION_INCREASE_DUE_TO_ALL_SETTING_ACTIVATE, ``0C``
DISCONNECT_CAUSED_BY_ENTER_PAIRING_MODE_WITH_FOLLOWING_FOR_LE_AUDIO_LIMITATION, ``0D``
DISCONNECT_CAUSED_BY_CHANGE_CONNECTION_WITH_FOLLOWING_FOR_LE_AUDIO_LIMITATION, ``0E``
DISCONNECT_CAUSED_BY_CHANGING_CONNECTION_STANDBY_MODE_CLASSIC_ONLY, ``0F`` …_LE_AUDIO_CLASSIC,
``10``
DISCONNECT_CAUSED_BY_ENTER_PAIRING_MODE_WITH_FOLLOWING_FOR_LE_AUDIO_LIMITATION_SETTING_ON_CONNECTION_MODE,
``11`` DISCONNECT_CAUSED_BY_CHANGE_CONNECTION_TO_LE_AUDIO_WITH_FOLLOWING_FOR_LE_AUDIO_LIMITATION;
KMP (``ProtocolAlertFlexibleMessageType``) adds ``12``
DISCONNECT_CAUSED_BY_ENTER_PAIRING_MODE_CLASSIC, ``13``
DISCONNECT_CAUSED_BY_CHANGE_CONNECTION_CLASSIC.

Fixed message (``v2/table1/alert/param/AlertMessageType``, same values in KMP
``AlertFixedMessageType``):

.. list-table::
   :header-rows: 1

   * - Byte
     - Message
     - Byte
     - Message
   * - ``00``
     - DISCONNECT_CAUSED_BY_CONNECTION_MODE_CHANGE
     - ``30``
     - DISCONNECT_CAUSED_BY_CHANGE_CONNECTION_CLASSIC
   * - ``01``
     - DISCONNECT_CAUSED_BY_CHANGING_KEY_ASSIGN
     - ``31``
     - DISCONNECT_CAUSED_BY_CHANGE_CONNECTION_WITH_FOLLOWING_FOR_LE_AUDIO_LIMITATION_VAS_CONNECTION_MODE
   * - ``02``
     - NEED_DISCONNECTION_FOR_UPDATING_FIRMWARE
     - ``32``
     - BISTO_LCH_ASSIGNMENT_AND_GATT_ACTIVATION_IS_IMPOSSIBLE
   * - ``03``
     - GOOGLE_ASSISTANT_IS_NOW_AVAILABLE
     - ``33``
     - TEAMS_MUST_BE_ASSIGNED_TO_EITHER_LEFT_OR_RIGHT
   * - ``05``
     - DUAL_ASSIGN_OF_VOICE_ASSISTANT_IS_UNAVAILABLE
     - ``34``
     - DISCONNECT\_…_ENTER_PAIRING_MODE\_…_ASSIGNABLE_SETTINGS_VA_QA_CONNECTION_MODE_QA
   * - ``06``
     - DISCONNECT_CAUSED_BY_CHANGING_MULTIPOINT_LDAC_DISABLE
     - ``35``
     - DISCONNECT\_…_CHANGE_CONNECTION\_…_ASSIGNABLE_SETTINGS_VA_QA_CONNECTION_MODE_QA
   * - ``07``
     - DISCONNECT_CAUSED_BY_CHANGING_MULTIPOINT
     - ``36``
     - DISCONNECT\_…_ENTER_PAIRING_MODE\_…_VAS_CONNECTION_MODE_PDM
   * - ``08``
     - BATTERY_CONSUMPTION_INCREASE_DUE_TO_EQ_AND_UPSCALING
     - ``37``
     - DISCONNECT\_…_CHANGE_CONNECTION\_…_VAS_CONNECTION_MODE_PDM
   * - ``09``
     - CAUTION_FOR_DUAL_ASSIGNMENT_OF_PLAYBACK_CONTROL
     - ``38``
     - DISCONNECT\_…_ENTER_PAIRING_MODE\_…_VAS_CONNECTION_MODE_QA
   * - ``0A``
     - CAUTION_FOR_DISABLE_TOUCH_SENSOR_PANEL
     - ``39``
     - DISCONNECT\_…_CHANGE_CONNECTION\_…_VAS_CONNECTION_MODE_QA
   * - ``0B``
     - CAUTION_FOR_DISABLE_TOUCH_SENSOR_PANEL_AND_RECONNECTION
     - ``40``
     - DISCONNECT\_…_ENTER_PAIRING_MODE\_…_VAS_CONNECTION_MODE_QA_PDM
   * - ``0C``
     - CAUTION_FOR_ABLE_TOUCH_SENSOR_PANEL
     - ``41``
     - DISCONNECT\_…_CHANGE_CONNECTION\_…_VAS_CONNECTION_MODE_QA_PDM
   * - ``0D``
     - CAUTION_FOR_ABLE_TOUCH_SENSOR_PANEL_AND_RECONNECTION
     - ``50``
     - CANT_USE_LDAC_WHILE_GATT_IS_ON_NO_RIGHT_SIDE_LIMITATION
   * - ``0E``
     - CAUTION_FOR_DISABLE_VOICE_ASSISTANT_ASSIGNABLE_BUTTON
     - ``51``
     - CAUTION_FOR_CHANGING_VOICE_ASSISTANT_TO_SIRI
   * - ``0F``
     - CAUTION_FOR_DISABLE_VOICE_ASSISTANT_ASSIGNABLE_SENSOR
     - ``52``
     - CAUTION_FOR_GATT_TO_OFF_CAUSED_BY_CHANGING_VOICE_ASSISTANT
   * - ``10``
     - CAUTION_FOR_DISABLE_VOICE_ASSISTANT_AND_RECONNECTION_ASSIGNABLE_BUTTON
     - ``53``
     - CAUTION_FOR_LDAC_990
   * - ``11``
     - CAUTION_FOR_DISABLE_VOICE_ASSISTANT_AND_RECONNECTION_ASSIGNABLE_SENSOR
     - ``54``
     - CAUTION_FOR_GATT_TO_ON_FOR_QA_EASY_SETTING
   * - ``12``
     - CAUTION_FOR_ABLE_VOICE_ASSISTANT_ASSIGNABLE_BUTTON
     - ``55``
     - CAUTION_FOR_FW_UPDATE_IN_PROGRESS_FOR_QA_EASY_SETTING
   * - ``13``
     - CAUTION_FOR_ABLE_VOICE_ASSISTANT_ASSIGNABLE_SENSOR
     - ``56``
     - DISCONNECT_CAUSED_BY_GATT_ON_FOR_EASY_SETTING
   * - ``14``
     - CAUTION_FOR_ABLE_VOICE_ASSISTANT_AND_RECONNECTION_ASSIGNABLE_BUTTON
     - ``57``
     - DISCONNECT_AND_CHANGE_KEY_ASSIGN_CAUSED_BY_GATT_ON_FOR_QA_EASY_SETTING
   * - ``15``
     - CAUTION_FOR_ABLE_VOICE_ASSISTANT_AND_RECONNECTION_ASSIGNABLE_SENSOR
     - ``58``
     - DISCONNECT_AND_CHANGE_VOICE_ASSISTANT_TO_SIRI_CAUSED_BY_GATT_ON_FOR_QA_EASY_SETTING
   * - ``16``
     - CAUTION_FOR_CHANGE_VOICE_ASSISTANT
     - ``59``
     - CAUTION_FOR_AUTO_VOLUME_OPTIMIZER_TO_ON
   * - ``17``
     - CAUTION_FOR_CHANGE_VOICE_ASSISTANT_TOUCH_SENSOR_PANEL
     - ``5A``
     - CAUTION_FOR_AUTO_VOLUME_TO_ON_SVC_IS_ON
   * - ``18``
     - CAUTION_FOR_CHANGE_VOICE_ASSISTANT_TOUCH_SENSOR_PANEL_MOBILE_OR_SIRI
     - ``5B``
     - CAUTION_FOR_AUTO_VOLUME_TO_ON_SVC_VOLUME_LIMITATION_IS_ON
   * - ``19``
     - FOREGROUND_CAUTION_NEED_DISCONNECTION_FOR_ENABLING_WAKE_WORD
     - ``5C``
     - CAUTION_FOR_EXCLUSIVE_EQ_CHANGING_AND_BGM_MODE
   * - ``1A``
     - FOREGROUND_CAUTION_WAKE_WORD_IS_AVAILABLE_ONLY_IN_USE_OF_ALEXA
     - ``5D``
     - CAUTION_FOR_CHANGE_KEY_ASSIGN_TO_OTHER_VOICE_ASSISTANT
   * - ``1B``
     - CAUTION_FOR_NOT_CONNECTED_COMPASS_MOUNTING_SIDE_RIGHT
     - ``5E``/``5F``
     - CAUTION_FOR_CHANGE_KEY_ASSIGN_TO_PLAYBACK_CONTROL_L / _R
   * - ``1C``
     - CAUTION_FOR_CONNECTION_MODE_SOUND_QUALITY_PRIOR
     - ``60``/``61``
     - CAUTION_FOR_CHANGE_KEY_ASSIGN_TO_NC_ASM_QUICK_ACCESS_L / _R
   * - ``1D``
     - CAUTION_FOR_FW_UPDATE_IN_PROGRESS
     - ``62``
     - CAUTION_FOR_CHANGE_KEY_ASSIGN_TO_VOICE_ASSISTANT_TO_NOT_SVA
   * - ``1E``
     - CAUTION_FOR_DISABLE_SAR_GM1
     - ``63``
     - CAUTION_FOR_CAN_USE_GOOGLE_HOT_WORD
   * - ``1F``
     - CAUTION_FOR_GATT_DISCONNECTION_FOR_SAR
     - ``64``
     - CAUTION_FOR_CALLING_WHEN_SVA_TRAINING
   * - ``20``
     - CAUTION_FOR_GATT_TO_ON
     - ``65``/``66``
     - CAUTION_FOR_CHANGE_KEY_ASSIGN_TO_BE_ENABLE / _DISABLE_REPEAT_TAP
   * - ``21``
     - CANT_ASSIGN_MS_AND_GOOGLE_ASSISTANT_AT_THE_SAME_TIME
     - ``67``
     - CAUTION_FOR_CHANGE_HEART_RATE_PROFILE_TO_ON
   * - ``22``
     - CAUTION_FOR_GATT_FOR_MS
     - ``68``
     - CAUTION_FOR_CHANGE_HEART_RATE_SENSOR_GREEN_LIGHT_TO_OFF
   * - ``23``
     - CAUTION_FOR_GATT_FOR_QUICK_ACCESS_SERVICE
     - ``70``
     - CAUTION_FOR_ENABLING_2_DEVICES_CONNECTION_WITH_LDAC
   * - ``24``
     - DISCONNECT_CAUSED_BY_GATT_ON
     - ``71``
     - CAUTION_FOR_CHANGING_TO_QUALITY_PRIOR_CONNECTION_MODE_WITH_2_DEVICES_CONNECTION
   * - ``25``
     - DISCONNECT_AND_CHANGE_KEY_ASSIGN_CAUSED_BY_GATT_ON
     - ``72``
     - CAUTION_FOR_CONNECTED_2_DEVICES_IN_BACKGROUND_WITH_LDAC
   * - ``26``
     - DISCONNECT_CAUSED_BY_CHANGING_KEY_ASSIGN_AND_CHANGE_GATT_TO_OFF
     - ``73``
     - WARNING_FOR_CHANGING_TO_LDAC_990_WITH_2_DEVICES_CONNECTION
   * - ``27``
     - DISCONNECT_CAUSED_BY_CHANGING_VOICE_ASSISTANT_AND_CHANGE_GATT_TO_OFF
     - ``74``
     - DISCONNECT\_…_CHANGE_CLASSIC_AUDIO_SOUND_QUALITY_PRIOR_FROM_LE_AUDIO
   * - ``28``
     - DISCONNECT_AND_CHANGE_VOICE_ASSISTANT_TO_SIRI_CAUSED_BY_GATT_ON
     - ``75``
     - DISCONNECT\_…_CHANGE_CLASSIC_AUDIO_CONNECTION_QUALITY_PRIOR_FROM_LE_AUDIO
   * - ``29``
     - CANT_USE_LDAC_WHILE_GATT_IS_ON
     - ``76``
     - DISCONNECT\_…_CHANGE_CLASSIC_AUDIO_SOUND_QUALITY_PRIOR
   * - ``2A``
     - CANT_USE_LDAC_IN_SOUND_QUALITY_PRIOR
     - ``77``
     - DISCONNECT\_…_CHANGE_CLASSIC_AUDIO_CONNECTION_QUALITY_PRIOR
   * - ``2B``
     - BATTERY_CONSUMPTION_INCREASE_DUE_TO_SOUND_FUNCTION_1
     - ``80``/``81``
     - CAUTION_FOR_TV_SOUND_BOOSTER_SETTING_ON / _OFF
   * - ``2C``
     - DISCONNECT_CAUSED_BY_CHANGING_CONNECTION_STANDBY_MODE_CLASSIC_ONLY
     - ``82``/``83``
     - CAUTION_FOR_SETTINGS_STAMINA_FROM_ON_TO_OFF (/_NO_LIGHTING_MODE)
   * - ``2D``
     - DISCONNECT_CAUSED_BY_CHANGING_CONNECTION_STANDBY_MODE_LE_AUDIO_CLASSIC
     - ``84``/``85``
     - CAUTION_FOR_SETTINGS_STAMINA_FROM_OFF_TO_ON (/_NO_LIGHTING_MODE)
   * - ``2E``
     - DISCONNECT_CAUSED_BY_ENTER_PAIRING_MODE_CLASSIC
     - ``86``/``87``
     - CAUTION_FOR_SETTINGS_SOUND_EFFECT_ON_STAMINA_ON (/_NO_LIGHTING)
   * - ``2F``
     - DISCONNECT\_…_ENTER_PAIRING_MODE\_…_FOR_LE_AUDIO_LIMITATION_VAS_CONNECTION_MODE
     - ``88``
     - CAUTION_FOR_SETTINGS_LIGHTING_MODE_ON_WHEN_STAMINA_ON
   * -
     -
     - ``90``
     - CAUTION_FOR_DIABLING_BGM_MODE
   * -
     -
     - ``91``/``92``
     - CAUTION_FOR_USB_SUBMERSION_MONITOR_DURING_NOT_CHARGING / _CASE_IN
   * -
     -
     - ``93``
     - TURN_KEY_EQ_SUCCESS
   * -
     -
     - ``94``/``95``
     - CAUTION_FOR_USB_OVERHEAT_DETECTION_DURING_NOT_CHARGING / _CASE_IN
   * -
     -
     - ``96``
     - TURN_KEY_EQ_DELETION_SUCCESS

(``…`` elides ``CAUSED_BY`` / ``WITH_FOLLOWING`` words of the full enum name; ``04`` is
unassigned.)

.. _system-settings-v1-v1table1paramalertinquiredtype-01-fixedmessage-02-vibratoralertnotification:

v1 (``v1/table1/param/AlertInquiredType``: ``01`` FIXED_MESSAGE, ``02`` VIBRATOR_ALERT_NOTIFICATION)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Ret capability
     - ``91`` | type | vibration pattern
     - ``em0/o1``
   * - Set status
     - ``94`` | type | CommonStatus
     - ``em0/d3``
   * - Ntfy param
     - ``99`` | ``01`` | message | action type
     - ``em0/o0``
   * - Set param, ``01``
     - ``98`` | ``01`` | message | action
     - ``em0/c3``, ``gm0/t``
   * - Set param, ``02``
     - ``98`` | ``02`` | ``00`` NO_PATTERN_SPECIFIED
     - ``em0/c3``, ``gm0/z0``

v1 enums (``v1/table1/param``) are **shifted by one** from v2: ``AlertMessageType`` ``01``
DISCONNECT_CAUSED_BY_CONNECTION_MODE_CHANGE, ``02`` DISCONNECT_CAUSED_BY_CHANGING_KEY_ASSIGN,
``03`` NEED_DISCONNECTION_FOR_UPDATING_FIRMWARE, ``04`` GOOGLE_ASSISTANT_IS_NOW_AVAILABLE, ``05``
DUAL_ASSIGN_OF_VOICE_ASSISTANT_IS_UNAVAILABLE, ``06``
DISCONNECT_CAUSED_BY_CHANGING_MULTIPOINT_TO_ON, ``07`` …_TO_OFF, ``08``
BATTERY_CONSUMPTION_INCREASE_DUE_TO_EQ_AND_UPSCALING; ``AlertActionType`` ``00`` CONFIRMATION_ONLY,
``01`` POSITIVE_NEGATIVE; ``AlertAction`` ``00`` NEGATIVE, ``01`` POSITIVE;
``AlertVibrationPattern`` ``00`` NO_USE, ``01`` ONE_PATTERN_ONLY.

.. _system-settings-examples:

Examples
--------

Frames with seq 0 (``sony_mdr.encode``):

.. list-table::
   :header-rows: 1

   * - Meaning
     - Payload
     - Frame
   * - v2 adaptive volume ON
     - ``F8 0A 00``
     - ``3E 0C 00 00 00 00 03 F8 0A 00 11 3C``
   * - v2 repeat-tap training: finish
     - ``F4 01 01``
     - ``3E 0E 00 00 00 00 03 F4 01 01 07 3C``
   * - v2/v1 get GENERAL_SETTING1 param
     - ``D6 D1``
     - ``3E 0C 00 00 00 00 02 D6 D1 B5 3C``
   * - v2 lighting custom colour R=10 G=20 B=30, echo
     - ``F8 11 00 0A 14 1E``
     - ``3E 0E 00 00 00 00 06 F8 11 00 0A 14 1E 59 3C``

.. _system-settings-hardware-verification:

Hardware verification
---------------------

Only firmware behaviour is left. Frames are seq 0, built with ``sony_mdr.encode`` (framing in
:doc:`transport.md <transport>`).

.. list-table::
   :header-rows: 1

   * - What to verify
     - Send (payload → frame)
     - Outcome → meaning
   * - CALL_SETTINGS (v2 t1 ``08``) support
     - ``06 00`` → ``3E 0C 00 00 00 00 02 06 00 14 3C``
     - ``F8`` in the ``07 00`` list → device implements it, continue below; absent → nothing to
       test on that device
   * - CALL_SETTINGS cap A / cap B and param A / param B
     - ``F0 08`` → ``3E 0C 00 00 00 00 02 F0 08 06 3C``; ``F6 08`` →
       ``3E 0C 00 00 00 00 02 F6 08 0C 3C``
     - Record ``F1 08 A B`` and ``F7 08 OnOff a b``; change the call-related setting on the device
       / Sony help guide and re-read: a and b moving within 0..A−1 and 0..B−1 → cap bytes are step
       counts and param bytes are the selected steps; any other relation → record the pairs for
       that model
   * - CALL_SETTINGS mode and test sound
     - ``F4 08 00`` → ``3E 0C 00 00 00 00 03 F4 08 00 0B 3C``; ``FC 08 00`` →
       ``3E 0C 00 00 00 00 03 FC 08 00 13 3C``; ``F4 08 01`` →
       ``3E 0C 00 00 00 00 03 F4 08 01 0C 3C``
     - ``F5 08 … 01 …`` (MODE_IN) then ``FD 08 00`` (ACK) with an audible test sound →
       mode/test-sound flow as the enums say; no ``F5``/``FD`` → firmware does not implement the
       flow
   * - AUTO_VOLUME_OPTIMIZER (v2 t2 ``03``) support
     - ``06 00`` (table 2) → ``3E 0E 00 00 00 00 02 06 00 16 3C``
     - ``F3`` in the list → follow with ``F2 03`` → ``3E 0E 00 00 00 00 02 F2 03 05 3C`` and
       ``F6 03`` → ``3E 0E 00 00 00 00 02 F6 03 09 3C`` (expect ``F3 03 EnDis``, ``F7 03 OnOff``);
       absent → device does not have it
   * - v2 ALERT capability
     - ``90 00`` → ``3E 0C 00 00 00 00 02 90 00 9E 3C``; ``90 01`` →
       ``3E 0C 00 00 00 00 02 90 01 9F 3C``
     - ``91 01 <pattern>`` (3 bytes) → same layout as v1 ``em0/o1``; other ``91`` bytes → record as
       the v2 layout; no ``91`` → v2 firmware does not implement it
