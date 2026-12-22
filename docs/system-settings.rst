.. _system-settings-system-generalsetting-and-alert-groups:

SYSTEM, GENERAL_SETTING and ALERT groups
========================================

Unverified against hardware; read from Sound Connect 13.4.0. Framing and tables:
:doc:`transport.md <transport>`.

Covered here: every SYSTEM inquired type in v1 table 1, v2 table 1 and v2 table 2 **except** speak
to chat (:doc:`speak-to-chat.md <speak-to-chat>`), assignable settings / NC-AMB button
(:doc:`nc-amb-button.md <nc-amb-button>`) and reset (:doc:`reset-settings.md <reset-settings>`);
plus the GENERAL_SETTING and ALERT groups.

.. _system-settings-conventions:

Conventions
-----------

- Payload notation: ``opcode | field | field``, one byte per field unless a size is given. ``u16``
  is big-endian. "N ×" is a repeated block whose count is the preceding byte.

- **v2 inverted enums**: ``00`` = ENABLE / ON, ``01`` = DISABLE / OFF. Written **EnDis** and
  **OnOff** below. ``CommonStatus`` is the same: ``00`` ENABLE, ``01`` DISABLE.

- v1 on/off values are **not** inverted (``00`` OFF, ``01`` ON) unless stated.

- "Status" = whether the function is currently usable; "param" = the user setting.

- Some inquired types are not confirmed in the app, only inferred, and may be unimplemented; they
  are marked "inferred" below.

- Lengths given as "exact N" are the exact total payload length required.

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

v1 table 1 has no SYSTEM_SET_STATUS (``F4``). Every GET is
``opcode | type`` (exact 2), except the GET_CAP of v2 table 2 type ``06`` and the GET_EXT of v2
table 2 type ``0D``.

.. _system-settings-inquired-type-index:

Inquired type index
-------------------

.. _system-settings-v2-table-1-datamdr-0x0c-v2table1systemparamsysteminquiredtype:

v2 table 1 (``DATA_MDR`` ``0x0C``)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Type
     - Name
     - App feature
   * - ``00``
     - VIBRATOR
     - Call vibration on/off
   * - ``01``
     - CONTROL_BY_WEARING (inferred)
     - Pause/play when taken off / put on
   * - ``02``
     - SMART_TALKING_MODE_TYPE1
     - see speak-to-chat.md
   * - ``03``
     - ASSIGNABLE_SETTINGS
     - see nc-amb-button.md
   * - ``04``
     - VOICE_ASSISTANT_SETTINGS
     - Voice assistant selection
   * - ``05``
     - VOICE_ASSISTANT_WAKE_WORD (inferred)
     - "Activate voice assistant with your voice"
   * - ``06``
     - WEARING_STATUS_DETECTOR
     - Earbud fit test ("find your best earbud tips")
   * - ``07``
     - EARPIECE_SELECTION
     - Earpiece type in use
   * - ``08``
     - CALL_SETTINGS
     - none: never requested (below)
   * - ``09``
     - RESET_SETTINGS
     - see reset-settings.md
   * - ``0A``
     - AUTO_VOLUME
     - Adaptive volume on/off
   * - ``0B``
     - FACE_TAP_TEST_MODE
     - Face tap test
   * - ``0C``
     - SMART_TALKING_MODE_TYPE2
     - see speak-to-chat.md
   * - ``0D``
     - QUICK_ACCESS
     - Quick Access (Spotify Tap etc.)
   * - ``0E``
     - ASSIGNABLE_SETTINGS_WITH_LIMITATION
     - see nc-amb-button.md
   * - ``0F``
     - HEAD_GESTURE_ON_OFF (inferred)
     - Head gestures (nod/shake to answer)
   * - ``10``
     - HEAD_GESTURE_TRAINING (inferred)
     - Head gesture training

The inferred types issue these messages: control-by-wearing GET_PARAM writes ``F6 01``,
voice-assistant wake-word GET_PARAM ``F6 05``, head-gesture-on-off GET_PARAM ``F6 0F``,
head-gesture-training GET_STATUS ``F2 10``.

When the app uses each inferred type (SYSTEM support functions are ``0xF0`` + type in each table,
written as signed bytes, e.g. ``(byte) -15`` = ``0xF1``):

.. list-table::
   :header-rows: 1

   * - Table / type
     - Support function
     - App action
   * - v1 ``03``
     - CONTROL_BY_WEARING ``0xF3``
     - sends GET_CAP ``F0 03``; the ``F1 03`` reply enables control by wearing
   * - v1 ``04``
     - AUTO_POWER_OFF ``0xF4``
     - sends GET_CAP ``F0 04``; the ``F1 04`` reply enables auto power off
   * - v2 t1 ``01``
     - PLAYBACK_CONTROL_BY_WEARING_REMOVING_HEADPHONE_ON_OFF ``0xF1``
     - no capability; control by wearing is set up at connect
   * - v2 t1 ``05``
     - VOICE_ASSISTANT_WAKE_WORD_ON_OFF ``0xF5``
     - no capability; wake word is set up at connect
   * - v2 t1 ``0F``, ``10``
     - HEAD_GESTURE_ON_OFF_TRAINING ``0xFF``
     - no capability; head gesture on/off and training are set up at connect
   * - v2 t2 ``0B``
     - MIC_ON_OFF_BY_HEADPHONE_OPERATION ``0xF9``
     - sends GET_CAP ``F0 0B`` on table 2; the reply enables mic on/off by headphone operation

.. _system-settings-v2-table-2-datamdrno2-0x0e-v2table2systemparamsysteminquiredtype:

v2 table 2 (``DATA_MDR_NO2`` ``0x0E``)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Type
     - Name
     - App feature
   * - ``00``
     - WEARING_STATUS_CHECKER
     - Wearing status check
   * - ``01``
     - REPEAT_TAP_TRAINING_MODE
     - Repeat-tap training
   * - ``02``
     - QUICK_ACCESS_EASY_SETTING
     - Quick Access one-step setup
   * - ``03``
     - AUTO_VOLUME_OPTIMIZER
     - none: never sent (below)
   * - ``04``
     - AUTO_VOLUME_WITH_LIMITATION
     - Adaptive volume with safe-listening limit
   * - ``05``
     - SONY_VOICE_ASSISTANT_SETTING_MTK_TRANSFER_SUPPORT_LANGUAGE_SWITCH
     - Sony voice assistant language
   * - ``06``
     - SONY_VOICE_ASSISTANT_COMMAND
     - Sony voice assistant commands / training
   * - ``07``
     - WEARING_DEVICE_INFORMATION
     - Earbud shape for wearing guide
   * - ``08``
     - WEARING_POSITION_JUDGMENT_BY_SENSOR
     - Wearing support measurement
   * - ``09``
     - LINK_AUTO_SWITCH_FOR_SPEAKER
     - Auto switch (speaker side)
   * - ``0A``
     - LINK_AUTO_SWITCH_FOR_HEADSETS
     - Auto switch to linked speaker (headset side)
   * - ``0B``
     - MIC_ON_OFF_BY_HEADPHONE_OPERATION (inferred)
     - Mic mute by headphone operation
   * - ``0C``
     - FUNCTION_CHANGE
     - Input source select (speakers)
   * - ``0D``
     - USB_BROWSER
     - USB file browser/playback
   * - ``0E``
     - LIGHTING_MODE
     - Speaker lighting mode
   * - ``0F``
     - VOICE_ASSISTANT_WITH_SPECIFIC_SETUP_LINK_SUPPORT
     - Voice assistant setup link
   * - ``10``
     - LIGHTING_DEFAULT_COLOR_COLOR_TYPE
     - Lighting default colour type
   * - ``11``
     - LIGHTING_DEFAULT_COLOR_CUSTOM_COLOR
     - Lighting custom RGB colour

(``0B`` is inferred and not confirmed in the app; its capability message writes ``F0 0B``.)

.. _system-settings-v1-table-1-datamdr-0x0c-v1table1paramsysteminquiredtype:

v1 table 1 (``DATA_MDR`` ``0x0C``)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Type
     - Name
     - App feature
   * - ``01``
     - VIBRATOR
     - Call vibration
   * - ``02``
     - POWER_SAVING_MODE
     - Power saving
   * - ``03``
     - CONTROL_BY_WEARING (inferred)
     - Pause when taken off
   * - ``04``
     - AUTO_POWER_OFF (inferred)
     - Auto power off
   * - ``05``
     - SMART_TALKING_MODE
     - see speak-to-chat.md
   * - ``06``
     - ASSIGNABLE_SETTINGS
     - see nc-amb-button.md

v2 auto power off is not in SYSTEM; it is POWER types ``04``/``05``, see
:doc:`power-and-common.md <power-and-common>`.

.. _system-settings-v2-table-1-system:

v2 table 1 SYSTEM
-----------------

.. _system-settings-00-vibrator-and-0a-autovolume:

``00`` VIBRATOR and ``0A`` AUTO_VOLUME
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Identical layouts for both types.

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Ret / ntfy status
     - ``F3``/``F5`` | type | EnDis (exact 3)
   * - Ret / set / ntfy param
     - ``F7``/``F8``/``F9`` | type | OnOff (exact 3)

No capability message for either type.

.. _system-settings-01-controlbywearing:

``01`` CONTROL_BY_WEARING
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Get status / param
     - ``F2`` / ``F6`` | ``01``
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``01`` | EnDis (exact 3)
   * - Ret / set / ntfy param
     - ``F7``/``F8``/``F9`` | ``01`` | OnOff (exact 3)

No capability message. v1 equivalent: type ``03`` below (different encoding).

.. _system-settings-04-voiceassistantsettings:

``04`` VOICE_ASSISTANT_SETTINGS
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Ret capability
     - ``F1`` | ``04`` | key type | N | N × VoiceAssistant
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``04`` | EnDis
   * - Ret / set / ntfy param
     - ``F7``/``F8``/``F9`` | ``04`` | VoiceAssistant (exact 3)

- **key type**: ``00``
  FIXED_BUTTON, ``01`` TOUCH_SENSOR_CONTROL_PANEL, ``02`` ASSIGNABLE_BUTTON, ``03``
  ASSIGNABLE_SENSOR.

- **VoiceAssistant**: ``30``
  VOICE_RECOGNITION (phone's assistant), ``31`` GOOGLE_ASSISTANT, ``32`` AMAZON_ALEXA, ``33``
  TENCENT_XIAOWEI, ``34`` SONY_VOICE_ASSISTANT, ``3F`` VOICE_ASSISTANT_ENABLED_IN_OTHER_DEVICE,
  ``FF`` NO_FUNCTION.

.. _system-settings-05-voiceassistantwakeword:

``05`` VOICE_ASSISTANT_WAKE_WORD
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``05`` | wake-word status (exact 3)
   * - Ret / set / ntfy param
     - ``F7``/``F8``/``F9`` | ``05`` | OnOff (exact 3)

Wake-word status: ``00`` ENABLE, ``01`` DISABLE, ``02``
INVISIBLE (hide the setting). The wake-word setting also responds to ALERT flexible messages.

.. _system-settings-06-wearingstatusdetector-earpiece-fitting-test:

``06`` WEARING_STATUS_DETECTOR (earpiece fitting test)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Ret capability
     - ``F1`` | ``06`` | detection time | N | N × (series | M | M × size)
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``06`` | EnDis | mode status | selected earpieces (u8) | mode result (exact
       6)
   * - Set status (enter/leave mode)
     - ``F4`` | ``06`` | mode status | selected earpieces (u8) (exact 4)
   * - Ret / ntfy param (progress)
     - ``F7``/``F9`` | ``06`` | op status | error | selected earpieces | current index | series |
       size (exact 8)
   * - Set param (run one test)
     - ``F8`` | ``06`` | operation | current index (u8) | series | size (exact 6)
   * - Get ext param
     - ``FA`` | ``06``
   * - Ret / ntfy ext param (result)
     - ``FB``/``FD`` | ``06`` | result L | result R | best series L | best series R | best size L |
       best size R (exact 8)

"detection time" is a u8 in **seconds**: the fit-test screens animate their progress bar over
the detection time in milliseconds (the value × 1000). Enums:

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
   * - Ret capability
     - ``F1`` | ``07`` | N | N × EarpieceSeries
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``07`` | EnDis
   * - Ret / set / ntfy param
     - ``F7``/``F8``/``F9`` | ``07`` | EarpieceSeries (exact 3)

There is no SET message for this type; the app only reads it.

.. _system-settings-08-callsettings:

``08`` CALL_SETTINGS
~~~~~~~~~~~~~~~~~~~~

The app never requests this type: support function CALL_SETTINGS (``0xF8``) is not in the
capability fetch, nothing builds a CALL_SETTINGS GET/SET, and no UI string mentions it. Field
names below are the enum names; the meaning of the unnamed bytes is under
:ref:`Hardware verification <system-settings-hardware-verification>`.

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Ret capability
     - ``F1`` | ``08`` | cap A (u8, 2..255) | cap B (u8, 2..255) (exact 4)
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``08`` | CommonStatus | setting mode | test sound status | calling status
       (exact 6)
   * - Set status
     - ``F4`` | ``08`` | mode operation (exact 3)
   * - Ret / set / ntfy param
     - ``F7``/``F8``/``F9`` | ``08`` | OnOff | param A (u8, unchecked) | param B (u8, unchecked)
       (exact 5)
   * - Set ext param
     - ``FC`` | ``08`` | test sound control (exact 3)
   * - Ntfy ext param
     - ``FD`` | ``08`` | test sound ack (exact 3)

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
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``0B`` | test mode status (exact 3)
   * - Set status
     - ``F4`` | ``0B`` | test mode operation (exact 3)
   * - Ntfy param (tap detected)
     - ``F9`` | ``0B`` | key | action (exact 4)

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
     - ``00`` DOUBLE_TAP, ``01`` TRIPLE_TAP, ``02`` SINGLE_TAP (``02`` is inferred; the
       confirmed handling rejects it)

.. _system-settings-0d-quickaccess:

``0D`` QUICK_ACCESS
~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Ret capability
     - ``F1`` | ``0D`` | QA key | key type | N | N × (action | function | M | M × function)
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``0D`` | EnDis
   * - Ret / set / ntfy param
     - ``F7``/``F8``/``F9`` | ``0D`` | N | N × function
   * - Ntfy ext param (triggered)
     - ``FD`` | ``0D`` | triggered function | N | N × (id | type | L | L bytes)

- Capability per action: action, then the **default** function, then the selectable functions.

- Param: one function per capability action, in capability order.

- **QA key**: ``00`` L_R_KEY, ``01`` NC_AMB_KEY, ``02``
  FIXED_QUICK_ACCESS_KEY. **key type**: ``00`` TOUCH_SENSOR, ``01`` BUTTON,
  ``02`` FACE_TAP. **action**: ``00`` SINGLE_TAP, ``01`` DOUBLE_TAP,
  ``02`` TRIPLE_TAP, ``03`` REPEAT_TAP, ``10`` SINGLE_TAP_AND_HOLD, ``11`` DOUBLE_TAP_AND_HOLD,
  ``21`` LONG_PRESS_THEN_ACTIVATE, ``22`` LONG_PRESS_DURING_ACTIVATE.

- **function**: an open byte. The app maps it to a service through the service-spec JSON, not a
  fixed enum. Values in this build:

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
     - mscbdy
     - Music Buddy

Any other byte is a service added to the server-side spec later; the app shows a byte with no spec
entry as ``-`` (``Assignable_Key_Setting_Function_Offline``).

- Ext-param items: id ``00`` SONG_TITLE, ``01``
  ARTIST_NAME, ``02`` PLAYBACK_STATUS; type ``00`` ENUM, ``01``
  RAW_DATA. Title/artist are RAW_DATA UTF-8; PLAYBACK_STATUS is ENUM with L = 1 and a
  playback-status byte.

- No GET_EXT_PARAM for this type: the ext param is notify-only.

.. _system-settings-0f-headgestureonoff-and-10-headgesturetraining:

``0F`` HEAD_GESTURE_ON_OFF and ``10`` HEAD_GESTURE_TRAINING
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Ret / ntfy status, ``0F``
     - ``F3``/``F5`` | ``0F`` | EnDis (exact 3)
   * - Ret / set / ntfy param, ``0F``
     - ``F7``/``F8``/``F9`` | ``0F`` | OnOff (exact 3)
   * - Ret status, ``10``
     - ``F3`` | ``10`` | EnDis (training available) (exact 3)
   * - Ntfy status, ``10``
     - ``F5`` | ``10`` | training status | EnDis (exact 4)
   * - Set status, ``10``
     - ``F4`` | ``10`` | training operation (exact 3)
   * - Ntfy param, ``10`` (gesture seen)
     - ``F9`` | ``10`` | gesture (exact 3)

Training operation: ``00`` START, ``01`` FINISH.
Training status: ``00`` IN_TEST_MODE, ``01``
OUT_OF_TEST_MODE. Gesture: ``00`` NOD, ``01`` SWING.

.. _system-settings-v2-table-2-system:

v2 table 2 SYSTEM
-----------------

GET_CAP is ``F0 | type`` (exact 2) for types ``01``, ``05``, ``07``, ``09``, ``0C``,
``0D``, ``0E``, ``0F``, ``10``; type ``06`` uses a paged GET_CAP (below). GET_PARAM accepts
``03``, ``04``, ``05``, ``09``, ``0A``, ``0C``, ``0E``, ``10``, ``11``. GET_STATUS
accepts any type.

.. _system-settings-00-wearingstatuschecker:

``00`` WEARING_STATUS_CHECKER
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``00`` | wearing status code (exact 3)

Wearing status code: ``00`` NORMAL, ``01`` ILLEGAL, ``02`` LEFT_SIDE_NOT_WEAR, ``03``
RIGHT_SIDE_NOT_WEAR, ``04`` BOTH_NOT_WEAR.

.. _system-settings-01-repeattaptrainingmode:

``01`` REPEAT_TAP_TRAINING_MODE
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Ret capability
     - ``F1`` | ``01`` | N (≥ 1) | N × (Key | key type)
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``01`` | training status (exact 3)
   * - Set status
     - ``F4`` | ``01`` | training operation (exact 3)
   * - Ntfy param
     - ``F9`` | ``01`` | Key | repeat-tap action (exact 4)

Key: ``00`` LEFT_SIDE, ``01`` RIGHT_SIDE, ``02`` CUSTOM, ``03`` C, ``04`` NC_AMB_KEY, ``05``
NC_AMBIENT_KEY; key type is as above. Training operation: ``00`` START, ``01`` FINISH. Training
status: ``00`` IN_TRAINING_MODE, ``01`` OUT_OF_TRAINING_MODE. Repeat-tap action: ``00`` MODE_IN,
``01`` MODE_OUT.

.. _system-settings-02-quickaccesseasysetting:

``02`` QUICK_ACCESS_EASY_SETTING
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Set param
     - ``F8`` | ``02`` | OnOff (GATT) | N | N × Preset | M | M × QA function
   * - Ntfy param
     - ``F9`` | ``02`` | result (exact 3)

One call sets GATT on/off, the assignable preset of each key (index = key order of the assignable
capability, as in nc-amb-button.md), and the Quick Access functions. Result: ``00`` OK, ``01``
CANCELED.

.. _system-settings-03-autovolumeoptimizer-and-04-autovolumewithlimitation:

``03`` AUTO_VOLUME_OPTIMIZER and ``04`` AUTO_VOLUME_WITH_LIMITATION
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Ret / ntfy status
     - ``F3``/``F5`` | type | EnDis (exact 3)
   * - Set param
     - ``F8`` | type | OnOff (exact 3)
   * - Ret / ntfy param, ``03``
     - ``F7``/``F9`` | ``03`` | OnOff (exact 3)
   * - Ret / ntfy param, ``04``
     - ``F7``/``F9`` | ``04`` | OnOff | N | N × limitation

Limitation: ``00`` IN_SAFE_VOLUME_LIMITATION.

``03`` is dead code in 13.4.0: it is accepted if received, but
support function AUTO_VOLUME_OPTIMIZER (table 2 ``0xF3``) is not in the capability fetch,
nothing constructs a ``03`` message, and the related fixed alert ``59``
CAUTION_FOR_AUTO_VOLUME_OPTIMIZER_TO_ON exists only as an enum value. The UI "Adaptive Volume
Control" (``AVC_Title``) is ``04`` or v2 table 1 ``0A``. Which devices report ``0xF3`` is under
:ref:`Hardware verification <system-settings-hardware-verification>`.

.. _system-settings-05-sonyvoiceassistantsettingmtktransfersupportlanguageswitch:

``05`` SONY_VOICE_ASSISTANT_SETTING_MTK_TRANSFER_SUPPORT_LANGUAGE_SWITCH
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Ret capability
     - ``F1`` | ``05`` | numOfFeature | EnDis resumable | EnDis TWS | EnDis background transfer | N
       | N × language (exact 7 + N)
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``05`` | EnDis
   * - Set status (enter/leave update mode)
     - ``F4`` | ``05`` | EnDis (exact 3)
   * - Ret param (current language)
     - ``F7`` | ``05`` | language (exact 3)
   * - Get ext param
     - ``FA`` | ``05``
   * - Ret ext param
     - ``FB`` | ``05`` | required time | L | category ID | L | serial | battery threshold |
       threshold for interrupting | L | unique ID | N | N × (language | L | service ID)

- numOfFeature is the count of feature flags that follow (3 here). The app never reads it;
  only payload length ≥ numOfFeature + 3 is required. The name matches the firmware-update
  capability block ``numOfFeature | resumable | trueWireless | supportBackgroundTransfer``
  (see :doc:`firmware-update.md <firmware-update>`).

- Strings are length-prefixed UTF-8 (≤ 128 read). Accepted ranges: required time 1..128,
  thresholds ≤ 100, N ≥ 1, every L ≥ 1.

- The data drives a firmware-transfer style language download; language switching itself is not a
  SET_PARAM.

- Language: ``00`` UNDEFINED, ``01``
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
   * - Get capability (paged)
     - ``F0`` | ``06`` | offset (u16) (exact 4)
   * - Ret capability
     - ``F1`` | ``06`` | continue flag | L | L bytes
   * - Set param (training mode)
     - ``F8`` | ``06`` | OnOff (exact 3)
   * - Ntfy param (detection)
     - ``F9`` | ``06`` | OnOff training | detect type | detect ID (exact 5)

- Paging: the app starts at offset 0 and adds each L while the flag
  (``00`` NOT_CONTINUE_DATA, ``01`` HAS_CONTINUE_DATA) says more follows. The
  concatenated bytes are a **ZIP** with one JSON entry: ``version`` (1), ``languageID``,
  ``commands[{id, command, isAssistant}]``, ``categories``, ``wakeWords[{id, word}]``.

- Detect type: ``00`` NONE, ``01`` WAKE_WORD, ``02`` COMMAND. Detect ID matches
  a JSON ``id``.

.. _system-settings-07-wearingdeviceinformation:

``07`` WEARING_DEVICE_INFORMATION
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Ret capability
     - ``F1`` | ``07`` | earphone shape | device supporter count (exact 4)

Earphone shape: ``00`` CANAL_TYPE, ``01`` OPEN_RING_DRIVER. The count is "Num Of Device
Supporter", the number of fitting supporters ("the silicone parts jutting out
like prongs", strings.xml ``WS_Msg2_TalkBack``, ``STRING_COMMON_FittingSupporters``). The count is
not used; the app instead decides "no fitting supporter" from the device ID, rewriting support
function WEARING_POSITION to WEARING_POSITION_WITHOUT_FITTING_SUPPORTER for ``03003002`` and
``03003033`` (see :doc:`models.md <models>`).

.. _system-settings-08-wearingpositionjudgmentbysensor:

``08`` WEARING_POSITION_JUDGMENT_BY_SENSOR
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``08`` | EnDis
   * - Set param
     - ``F8`` | ``08`` | ``00`` JUDGMENT_START (exact 3)
   * - Ntfy param (result)
     - ``F9`` | ``08`` | op status | N | N × (code | value) left | N × (code | value) right | left
       X,Y,Z (3 × u16) | right X,Y,Z (3 × u16) (exact 16 + 4N)

With N = 0 the app treats the axes as 0. Operation status: ``00`` JUDGMENT_COMPLETED_SUCCESSFULLY,
``01`` JUDGMENT_COMPLETED_UNSUCCESSFULLY. Code: ``00`` NONE, ``01``
UNKNOWN, ``02`` FRONT_AND_BACK, ``03`` UP_AND_DOWN, ``04`` LEFT_AND_RIGHT, ``05`` RIGHT_ANGLE_TILT.
Value: ``00`` OK, ``01`` NG.

.. _system-settings-09-linkautoswitchforspeaker:

``09`` LINK_AUTO_SWITCH_FOR_SPEAKER
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Ret capability
     - ``F1`` | ``09`` | speaker identifier (u16) (exact 4)
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``09`` | EnDis | OnOff stereo-pair | partner speaker identifier (u16) (exact
       6)
   * - Set param
     - ``F8`` | ``09`` | action (exact 3)
   * - Ret / ntfy param
     - ``F7``/``F9`` | ``09`` | N (0..8) | N × BD address (17 ASCII bytes) (exact 3 + 17N)

Action: ``00`` REGISTER, ``01`` UNREGISTER. BD addresses are the
registered smartphones, as text ``XX:XX:XX:XX:XX:XX``.

.. _system-settings-0a-linkautoswitchforheadsets:

``0A`` LINK_AUTO_SWITCH_FOR_HEADSETS
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``0A`` | EnDis
   * - Set param
     - ``F8`` | ``0A`` | OnOff | speaker identifier (u16) (exact 5)
   * - Ret / ntfy param
     - ``F7``/``F9`` | ``0A`` | OnOff | speaker identifier (u16) | smartphone BD address (17 ASCII)
       (exact 22)

.. _system-settings-0b-miconoffbyheadphoneoperation:

``0B`` MIC_ON_OFF_BY_HEADPHONE_OPERATION
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Ret capability
     - ``F1`` | ``0B`` | key type (exact 3)
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``0B`` | EnDis
   * - Ret / set / ntfy param
     - ``F7``/``F8``/``F9`` | ``0B`` | OnOff mic on/off by operation | OnOff mic-off sound effect
       (exact 4)

Key type: ``00`` TOUCH_SENSOR, ``01`` BUTTON,
``02`` FACE_TAP.

.. _system-settings-0c-functionchange:

``0C`` FUNCTION_CHANGE
~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Ret capability
     - ``F1`` | ``0C`` | N | N × function (exact 3 + N)
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``0C`` | EnDis
   * - Ret / set / ntfy param
     - ``F7``/``F8``/``F9`` | ``0C`` | function (exact 3)

Playback function: ``00`` AUDIO_IN, ``01`` USB, ``02`` BT_AUDIO, ``03`` OPTICAL, ``04`` RCA,
``05`` XLR, ``06`` USB_C.

.. _system-settings-0d-usbbrowser:

``0D`` USB_BROWSER
~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Ret capability
     - ``F1`` | ``0D`` | items per transaction (u16)
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``0D`` | EnDis
   * - Set param
     - ``F8`` | ``0D`` | command [| index (u16)] (exact 3, or 5 with index)
   * - Ntfy param
     - ``F9`` | ``0D`` | command | request result [| index (u16)] (exact 4 or 6)
   * - Get ext param
     - ``FA`` | ``0D`` | info type (exact 3)
   * - Ret ext param, SIZE
     - ``FB`` | ``0D`` | ``00`` | size (u16) (exact 5)
   * - Ret / ntfy ext param, DIRECTORY_STATUS
     - ``FB``/``FD`` | ``0D`` | ``03`` | layer status | directory index (u16) (exact 6)
   * - Ret / ntfy ext param, CURRENT_DIRECTORY_STATUS
     - ``FB``/``FD`` | ``0D`` | ``04`` | layer status | directory index (u16) | file index (u16)
       (exact 8)
   * - Set ext param (request items)
     - ``FC`` | ``0D`` | start index (u16) (exact 4)
   * - Ntfy ext param, items
     - ``FD`` | ``0D`` | ``01``/``02`` | request result | N | N × item

- Command: ``00`` BROWSE_DIRECTORIES (no index), ``01`` BROWSE_FILES,
  ``02`` PLAY_ITEM (index needed).

- Info type: ``00`` SIZE, ``01`` DIRECTORY, ``02`` FILE, ``03``
  DIRECTORY_STATUS, ``04`` CURRENT_DIRECTORY_STATUS. GET/RET use ``00``/``03``/``04``; NTFY uses
  ``01``..``04``.

- Item, DIRECTORY: index (u16) \| L \| name (UTF-8). Item, FILE: directory (u16) \| index (u16) \|
  L \| name.

- Layer status: ``00`` SOME_ITEM_IS_PLAYING, ``01`` SOME_ITEM_IS_SELECTED, ``02``
  NOT_SELECTED. Request result: ``00`` ACCEPTED, ``01`` DECLINED.

- Index field names: DIRECTORY_INDEX, FILE_INDEX, SIZE.

.. _system-settings-0e-lightingmode:

``0E`` LIGHTING_MODE
~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Ret capability
     - ``F1`` | ``0E`` | N | N × mode | M | M × exclusive function (exact 4 + N + M)
   * - Ret / ntfy status
     - ``F3``/``F5`` | ``0E`` | EnDis
   * - Ret / set / ntfy param
     - ``F7``/``F8``/``F9`` | ``0E`` | mode (exact 3)

Lighting mode: ``00`` LIGHT_OFF, ``01`` DELIGHTFUL, ``02`` RAVE, ``03`` CHILL, ``04`` STROBE,
``05`` GRADATION, ``07`` PARTY_ALL_FLASHING, ``08`` PARTY_RANDOM, ``09`` PARTY_CIRCLE, ``0A`` BEAT,
``0B`` WAVE, ``0C`` MELLOW, ``0D`` HOT, ``0E`` COOL, ``0F`` CUTE, ``10`` FRESH, ``11``
CALM_DAYLIGHT. Exclusive function: ``00`` STAMINA.

.. _system-settings-0f-voiceassistantwithspecificsetuplinksupport:

``0F`` VOICE_ASSISTANT_WITH_SPECIFIC_SETUP_LINK_SUPPORT
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Ret capability
     - ``F1`` | ``0F`` | BD address (17 ASCII, ``XX:XX:XX:XX:XX:XX``) (exact 19)

The address is the one the app hands to the voice-assistant setup link.

.. _system-settings-10-lightingdefaultcolorcolortype-and-11-lightingdefaultcolorcustomcolor:

``10`` LIGHTING_DEFAULT_COLOR_COLOR_TYPE and ``11`` LIGHTING_DEFAULT_COLOR_CUSTOM_COLOR
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Ret capability, ``10``
     - ``F1`` | ``10`` | N | N × colour type (exact 3 + N)
   * - Ret / set / ntfy param, ``10``
     - ``F7``/``F8``/``F9`` | ``10`` | colour type (exact 3)
   * - Set param, ``11``
     - ``F8`` | ``11`` | OnOff notify-required | R | G | B (exact 6)
   * - Ret / ntfy param, ``11``
     - ``F7``/``F9`` | ``11`` | R | G | B (exact 5)

Lighting colour type: ``00`` MULTI_COLOR, ``01`` WHITE, ``02`` CUSTOM_COLOR. The first SET byte is
the app's "ntfyRequired" flag, so ON asks the device to echo an ``F9``.

.. _system-settings-v1-table-1-system:

v1 table 1 SYSTEM
-----------------

GET_CAP / GET_STATUS / GET_PARAM are ``F0``/``F2``/``F6 | type``. For types other than
``05``/``06``, RET/NTFY_STATUS is one ``CommonStatus`` byte.

.. list-table::
   :header-rows: 1

   * - Type
     - Message
     - Bytes
   * - ``01`` VIBRATOR
     - Ret capability
     - ``F1`` | ``01`` | ``00`` ON_OFF
   * - ``01``
     - Ret / ntfy status
     - ``F3``/``F5`` | ``01`` | CommonStatus
   * - ``01``
     - Ret / set / ntfy param
     - ``F7``/``F8``/``F9`` | ``01`` | ``00`` ON_OFF | ``00`` OFF / ``01`` ON
   * - ``02`` POWER_SAVING_MODE
     - Ret capability
     - ``F1`` | ``02`` | ``00`` ON_OFF
   * - ``02``
     - Ret / ntfy status
     - ``F3``/``F5`` | ``02`` | CommonStatus
   * - ``02``
     - Ret / set / ntfy param
     - ``F7``/``F8``/``F9`` | ``02`` | ``00`` ON_OFF | ``00`` OFF / ``01`` ON
   * - ``03`` CONTROL_BY_WEARING (inferred)
     - Ret capability
     - ``F1`` | ``03`` | ``00`` ON_OFF (exact 3)
   * - ``03``
     - Ret / ntfy status
     - ``F3``/``F5`` | ``03`` | ``00`` ENABLE / ``01`` DISABLE (exact 3)
   * - ``03``
     - Ret / set / ntfy param
     - ``F7``/``F8``/``F9`` | ``03`` | ``00`` ON_OFF | ``00`` OFF / ``01`` ON (exact 4)
   * - ``04`` AUTO_POWER_OFF (inferred)
     - Ret capability
     - ``F1`` | ``04`` | N | N × element (exact 3 + N)
   * - ``04``
     - Ret / ntfy status
     - ``F3``/``F5`` | ``04`` | ``00`` ENABLE / ``01`` DISABLE (exact 3)
   * - ``04``
     - Ret / set / ntfy param
     - ``F7``/``F8``/``F9`` | ``04`` | ``01`` ACTIVE_AND_SELECT_TIME_ID | active element |
       last-selected element (exact 5)

- Enums: setting type ``00`` ON_OFF; setting value ``00`` OFF, ``01`` ON; status ``00`` ENABLE,
  ``01`` DISABLE (inferred).

- Auto-power-off element: ``00`` 5 min, ``01`` 30 min, ``02``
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
     - GET / RET / SET / NTFY_PARAM (``D9`` is spelled ``GENERAL_SETTING_NTNY_PARAM``)

Inquired type: ``D1`` GENERAL_SETTING1, ``D2`` GENERAL_SETTING2, ``D3``
GENERAL_SETTING3, ``D4`` GENERAL_SETTING4 (v2 only). v1 accepts any type whose high nibble is ``D``.

.. list-table::
   :header-rows: 1

   * - Message
     - v1 bytes
     - v2 bytes
   * - Get capability
     - ``D0`` | type | display language
     - same
   * - Ret capability, boolean
     - ``D1`` | type | **text** | setting type
     - ``D1`` | type | setting type | **text**
   * - Ret capability, list
     - ``D1`` | type | text | setting type | N | N × text
     - ``D1`` | type | setting type | text | N | N × text
   * - Get status
     - ``D2`` | type
     - same
   * - Ret / ntfy status
     - ``D3``/``D5`` | type | CommonStatus
     - ``D3``/``D5`` | type | EnDis
   * - Get param
     - ``D6`` | type
     - same
   * - Ret / set / ntfy param, boolean
     - ``D7``/``D8``/``D9`` | type | setting type | value
     - same
   * - Ret / set / ntfy param, list
     - ``D7``/``D8``/``D9`` | type | setting type | index (0..63)
     - same

- **text** = format \| L1 \| title (UTF-8) \| L2 \| summary (UTF-8). v1 treats L outside 1..128 as
  empty. List N is 1..64.

- Capability field order differs by version: v1 text first, v2 setting type first (at byte 2).

- Enums differ by version:

.. list-table::
   :header-rows: 1

   * - Enum
     - v1
     - v2
   * - setting type
     - ``01`` BOOLEAN, ``02`` LIST
     - ``00`` BOOLEAN, ``01`` LIST
   * - format
     - ``01`` RAW_NAME, ``02`` ENUM_NAME
     - ``00`` RAW_NAME, ``01`` ENUM_NAME
   * - boolean value
     - ``00`` OFF, ``01`` ON
     - ``00`` ON, ``01`` OFF

- Display language: ``00`` UNDEFINED, ``01`` ENGLISH,
  ``02`` FRENCH, ``03`` GERMAN, ``04`` SPANISH, ``05`` ITALIAN, ``06`` PORTUGUESE, ``07`` DUTCH,
  ``08`` SWEDISH, ``09`` FINNISH, ``0A`` RUSSIAN, ``0B`` JAPANESE, ``0C`` SIMPLIFIED_CHINESE,
  ``0D`` BRAZILIAN_PORTUGUESE, ``0E`` TRADITIONAL_CHINESE, ``0F`` KOREAN, ``10`` TURKISH, ``11``
  UKRAINE (inferred).

- ENUM_NAME strings the app knows: titles
  ASSIGNABLE_KEY_SETTING(_FOR_SEPARATED, _NC, _NCAMB, _CUSTOM, _C,
  _FOR_SEPARATED_R), VOICE_GUIDANCE_SETTING, TOUCH_PANEL_SETTING, MULTIPOINT_SETTING,
  FACETAP_SETTING, SELECTABLE_FACETAP_SETTING, SIDETONE_SETTING, TWS_ONE_SIDE_USE_NCASM_SETTING,
  TAP_SENSITIVITY_SETTING; summaries
  MULTIPOINT_SETTING_SUMMARY(_LDAC_AVAILABLE), FACETAP_SETTING_SUMMARY, SIDETONE_SETTING_SUMMARY,
  TWS_ONE_SIDE_USE_NCASM_SETTING_SUMMARY, TAP_SENSITIVITY_SETTING_SUMMARY; list elements
  ASSIGNABLE_KEY_ELEM\_*, VOICE_GUIDANCE_ELEM\_<language>,
  SELECTABLE_FACETAP_ELEM_HIGH/LOW/OFF, TAP_SENSITIVITY_SETTING_ELEM_HIGH/LOW.

- App use: the app fetches status (``D2``→``D3``) then param (``D6``→``D7``) and observes
  ``D5``/``D9``.

.. _system-settings-alert-table-1:

ALERT (table 1)
---------------

Device-initiated dialogs. The device sends NTFY_PARAM; the user's answer goes back as SET_PARAM.

.. _system-settings-v2-v2table1alertparamalertinquiredtype:

v2
~~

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
   * - Get status
     - ``92`` | ``03`` or ``05`` (exact 2)
   * - Ret status, ``03``
     - ``93`` | ``03`` | N | N × voice assistant type
   * - Ret / ntfy status, ``05``
     - ``93``/``95`` | ``05`` | OnOff (exact 3)
   * - Set status, ``00`` / ``04``
     - ``94`` | ``00`` or ``04`` | ``00`` ENABLE (exact 3)
   * - Set status, ``05``
     - ``94`` | ``05`` | confirmation (exact 3)
   * - Ntfy param, ``00`` / ``04``
     - ``99`` | type | message | action type (exact 4)
   * - Ntfy param, ``02``
     - ``99`` | ``02`` | L/R message | default side (exact 4)
   * - Ntfy param, ``06``
     - ``99`` | ``06`` | flexible message | N | N × item ID | action type (exact 5 + N)
   * - Set param, ``00`` / ``04``
     - ``98`` | type | message | action (exact 4)
   * - Set param, ``02``
     - ``98`` | ``02`` | L/R message | L/R action (exact 4)
   * - Set param, ``06``
     - ``98`` | ``06`` | flexible message | action (exact 4)
   * - Set param, ``01``
     - ``98`` | ``01`` | ``00`` NO_PATTERN_SPECIFIED (exact 3)

``ALERT_GET/RET_CAPABILITY`` (``90``/``91``) exist in v2 but are not implemented (only the
fixed/flexible NTFY and SET messages are), so the app never sends ``90`` and drops ``91``.
The v1 layout is ``91 | type | AlertVibrationPattern``; whether v2 firmware answers ``90`` is under
:ref:`Hardware verification <system-settings-hardware-verification>`.

.. list-table::
   :header-rows: 1

   * - Enum
     - Values
   * - action type
     - ``00`` CONFIRMATION_ONLY, ``01`` POSITIVE_NEGATIVE, ``02`` POSITIVE_CONFIRMATION_WITH_REPLY
   * - action
     - ``00`` NEGATIVE, ``01`` POSITIVE
   * - L/R action
     - ``00`` NEGATIVE, ``01`` LEFT, ``02`` RIGHT
   * - default side
     - ``00`` LEFT, ``01`` RIGHT
   * - confirmation
     - ``00`` CONFIRMED, ``01`` CONFIRMED_DONT_SHOW_AGAIN
   * - voice assistant type
     - ``00`` GOOGLE_ASSISTANT, ``01`` AMAZON_ALEXA, ``02`` TENCENT_XIAOWEI
   * - L/R message
     - ``00``/``01`` CAUTION_FOR_CHANGE_VOICE_ASSISTANT_ASSIGNABLE_BUTTON/_SENSOR, ``02``/``03``
       …_WITHOUT_REBOOT_ASSIGNABLE_BUTTON/_SENSOR, ``04``/``05``
       …_WITH_SVA_ASSIGNABLE_BUTTON/_SENSOR
   * - item ID
     - ``00`` EQUALIZER, ``01`` DSEE, ``02`` SPEAK_TO_CHAT, ``03`` AUTO_VOLUME_CONTROL, ``04``
       ACTIVATE_VOICE_ASSISTANT_WITH_YOUR_VOICE, ``05`` GATT, ``06`` LDAC, ``07``
       SOUND_QUALITY_PRIOR, ``08`` GOOGLE_ASSISTANT, ``09`` VOICE_ASSISTANT, ``0A`` FW_UPDATE,
       ``0B`` MULTI_POINT, ``0C`` VOICE_ASSISTANT_WAKE_WORD, ``0D`` BGM_MODE, ``0E``
       BATTERY_SAFE_MODE, ``0F`` HEAD_TRACKING, ``10`` LE_AUDIO, ``11`` IMMERSIVE_AUDIO, ``12``
       LINK_AUTO_SWITCHING, ``13`` AUTO_PLAY_PARTIAL_FUNCTION, ``14`` NOISE_CANCELLING, ``15``
       SOUND_AR, ``16`` VOICE_UI, ``17`` QUICK_ACCESS, ``18`` CONNECTION_MODE, ``19`` AUTO_PLAY,
       ``1A`` AURACAST_RECEIVER_ASSIST (inferred)

Flexible message: ``00``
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
``12`` DISCONNECT_CAUSED_BY_ENTER_PAIRING_MODE_CLASSIC and ``13``
DISCONNECT_CAUSED_BY_CHANGE_CONNECTION_CLASSIC are inferred.

Fixed message:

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

v1 (``01`` FIXED_MESSAGE, ``02`` VIBRATOR_ALERT_NOTIFICATION)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Ret capability
     - ``91`` | type | vibration pattern
   * - Set status
     - ``94`` | type | CommonStatus
   * - Ntfy param
     - ``99`` | ``01`` | message | action type
   * - Set param, ``01``
     - ``98`` | ``01`` | message | action
   * - Set param, ``02``
     - ``98`` | ``02`` | ``00`` NO_PATTERN_SPECIFIED

v1 enums are **shifted by one** from v2: fixed message ``01``
DISCONNECT_CAUSED_BY_CONNECTION_MODE_CHANGE, ``02`` DISCONNECT_CAUSED_BY_CHANGING_KEY_ASSIGN,
``03`` NEED_DISCONNECTION_FOR_UPDATING_FIRMWARE, ``04`` GOOGLE_ASSISTANT_IS_NOW_AVAILABLE, ``05``
DUAL_ASSIGN_OF_VOICE_ASSISTANT_IS_UNAVAILABLE, ``06``
DISCONNECT_CAUSED_BY_CHANGING_MULTIPOINT_TO_ON, ``07`` …_TO_OFF, ``08``
BATTERY_CONSUMPTION_INCREASE_DUE_TO_EQ_AND_UPSCALING; action type ``00`` CONFIRMATION_ONLY,
``01`` POSITIVE_NEGATIVE; action ``00`` NEGATIVE, ``01`` POSITIVE;
vibration pattern ``00`` NO_USE, ``01`` ONE_PATTERN_ONLY.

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
     - ``91 01 <pattern>`` (3 bytes) → same layout as the v1 Ret capability; other ``91`` bytes →
       record as the v2 layout; no ``91`` → v2 firmware does not implement it
