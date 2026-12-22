.. _playback-and-audio-playback-audio-and-optimizer-play-audio-opt-vpt-sports:

Playback, audio and optimizer (PLAY, AUDIO, OPT, VPT, SPORTS)
=============================================================

Unverified against hardware; read from Sound Connect 13.4.0. All of these groups are in **command
table 1** (``DATA_MDR``, ``0x0C``). Notation below: ``opcode | field | field …``, one byte per
field unless a size is given, hex values. ``type`` = inquired type.

.. _playback-and-audio-opcodes:

Opcodes
-------

"–" = opcode does not exist in that table.

.. list-table::
   :header-rows: 1

   * - Opcode
     - v1 name
     - v2 name
   * - ``0x40`` / ``0x41``
     - VPT_GET_CAPABILITY / VPT_RET_CAPABILITY
     - (LEA)
   * - ``0x42`` / ``0x43``
     - VPT_GET_STATUS / VPT_RET_STATUS
     - (LEA)
   * - ``0x45``
     - VPT_NTFY_STATUS
     - (LEA)
   * - ``0x46`` / ``0x47`` / ``0x48`` / ``0x49``
     - VPT_GET_PARAM / VPT_RET_PARAM / VPT_SET_PARAM / VPT_NTFY_PARAM
     - (LEA)
   * - ``0x80`` / ``0x81``
     - OPT_GET_CAPABILITY / OPT_RET_CAPABILITY
     - same
   * - ``0x82`` / ``0x83`` / ``0x84`` / ``0x85``
     - OPT_GET_STATUS / OPT_RET_STATUS / OPT_SET_STATUS / OPT_NTFY_STATUS
     - same
   * - ``0x86`` / ``0x87``
     - OPT_GET_PARAM / OPT_RET_PARAM
     - same
   * - ``0x88``
     - –
     - OPT_SET_PARAM
   * - ``0x89``
     - OPT_NTFY_PARAM
     - same
   * - ``0xA0`` / ``0xA1``
     - PLAY_GET_CAPABILITY / PLAY_RET_CAPABILITY
     - same
   * - ``0xA2`` / ``0xA3`` / ``0xA4`` / ``0xA5``
     - PLAY_GET_STATUS / PLAY_RET_STATUS / PLAY_SET_STATUS / PLAY_NTFY_STATUS
     - same
   * - ``0xA6`` / ``0xA7`` / ``0xA8`` / ``0xA9``
     - PLAY_GET_PARAM / PLAY_RET_PARAM / PLAY_SET_PARAM / PLAY_NTFY_PARAM
     - same
   * - ``0xB0`` / ``0xB1``
     - SPORTS_GET_CAPABILITY / SPORTS_RET_CAPABILITY
     - (SAR_AUTO_PLAY)
   * - ``0xB2`` / ``0xB3`` / ``0xB5``
     - SPORTS_GET_STATUS / SPORTS_RET_STATUS / SPORTS_NTFY_STATUS
     - (SAR_AUTO_PLAY)
   * - ``0xB6`` / ``0xB7`` / ``0xB8`` / ``0xB9``
     - SPORTS_GET_PARAM / SPORTS_RET_PARAM / SPORTS_SET_PARAM / SPORTS_NTFY_PARAM
     - (SAR_AUTO_PLAY)
   * - ``0xBA`` / ``0xBB`` / ``0xBC`` / ``0xBD``
     - SPORTS_GET_EXTENDED_PARAM / SPORTS_RET_EXTENDED_PARAM / SPORTS_SET_EXTENDED_PARAM /
       SPORTS_NTFY_EXTENDED_PARAM
     - –
   * - ``0xE0`` / ``0xE1``
     - AUDIO_GET_CAPABILITY / AUDIO_RET_CAPABILITY
     - same
   * - ``0xE2`` / ``0xE3``
     - AUDIO_GET_STATUS / AUDIO_RET_STATUS
     - same
   * - ``0xE4``
     - –
     - AUDIO_SET_STATUS
   * - ``0xE5``
     - AUDIO_NTFY_STATUS
     - same
   * - ``0xE6`` / ``0xE7`` / ``0xE8`` / ``0xE9``
     - AUDIO_GET_PARAM / AUDIO_RET_PARAM / AUDIO_SET_PARAM / AUDIO_NTFY_PARAM
     - same

There is no ``VPT_SET_STATUS``, ``SPORTS_SET_STATUS``, v1 ``OPT_SET_PARAM`` or v1
``AUDIO_SET_STATUS``.

Every GET is ``opcode | type`` (2 bytes) unless stated otherwise. RET answers GET; NTFY is
unsolicited and has the same layout as the matching RET.

.. _playback-and-audio-shared-enums:

Shared enums
------------

.. list-table::
   :header-rows: 1

   * - Enum
     - Values
     - Notes
   * - v1 ``CommonStatus``
     - ``00`` ENABLE, ``01`` DISABLE
     - same encoding as v2 ``EnableDisable``
   * - v2 ``EnableDisable``
     - ``00`` ENABLE, ``01`` DISABLE
     -
   * - v2 ``OnOffSettingValue``
     - ``00`` ON, ``01`` OFF
     - inverted
   * - v1 ``CommonOnOffSettingType``
     - ``00`` ON_OFF
     -
   * - v1 ``CommonOnOffSettingValue``
     - ``00`` OFF, ``01`` ON
     - **not** inverted (v1)

.. _playback-and-audio-function-types-support-function-list-that-enable-these-features:

Function types (support-function list) that enable these features
-----------------------------------------------------------------

The v1 and v2 function types are table 1 entries. The app instantiates a feature only when the
device lists the function.

.. list-table::
   :header-rows: 1

   * - v1 byte
     - v1 name
     - v2 byte
     - v2 name
   * - ``12``
     - UPSCALING_INDICATOR
     - ``13``
     - UPSCALING_INDICATOR
   * - ``13``
     - CODEC_INDICATOR
     - ``12``
     - CODEC_INDICATOR
   * - ``41``
     - VPT
     - –
     - –
   * - ``42``
     - SOUND_POSITION
     - –
     - –
   * - ``81``
     - NC_OPTIMIZER
     - ``80`` / ``81`` / ``82``
     - NC_OPTIMIZER_PERSONAL_BAROMETRIC / _PERSONAL / _BAROMETRIC
   * - –
     - –
     - ``83``
     - SOUND_FIELD_OPTIMIZATION
   * - –
     - –
     - ``84``
     - TV_SOUND_BOOSTER
   * - ``A1``
     - PLAYBACK_CONTROLLER
     - ``A1``
     - PLAYBACK_CONTROLLER_WITH_CALL_VOLUME_ADJUSTMENT
   * - –
     - –
     - ``A2``
     - PLAYBACK_CONTROLLER_WITH_CALL_VOLUME_ADJUSTMENT_AND_MUTE
   * - –
     - –
     - ``A3``
     - PLAYBACK_CONTROLLER_WITH_CALL_VOLUME_ADJUSTMENT_AND_FUNCTION_CHANGE
   * - –
     - –
     - ``A4``
     - PLAYBACK_CONTROLLER_WITH_FUNCTION_CHANGE
   * - –
     - –
     - table 2 ``FB``
     - USB_BROWSER (gates PLAY_MODE)
   * - ``B1``
     - TRAINING_MODE
     - –
     - –
   * - ``E1``
     - CONNECTION_MODE
     - ``E1``
     - CONNECTION_MODE_SOUND_QUALITY_CONNECTION_QUALITY
   * - ``E2``
     - UPSCALING
     - ``E2``
     - UPSCALING_AUTO_OFF
   * - –
     - –
     - ``E3``
     - CONNECTION_MODE\_…_WITH_LDAC_STATUS\_…
   * - –
     - –
     - ``E4``
     - BGM_MODE_SMALL_MIDDLE_LARGE
   * - –
     - –
     - ``E5``
     - UPMIX_CINEMA
   * - –
     - –
     - ``E6``
     - LISTENING_OPTION (UI umbrella, no inquired type)
   * - –
     - –
     - ``E7``
     - CONNECTION_MODE_CLASSIC_AUDIO_LE_AUDIO
   * - –
     - –
     - ``E8``
     - VOICE_CONTENTS
   * - –
     - –
     - ``E9``
     - SOUND_LEAKAGE_REDUCTION
   * - –
     - –
     - ``EA``
     - LISTENING_OPTION_ASSIGN_CUSTOMIZABLE
   * - –
     - –
     - ``EB``
     - BGM_MODE_SMALL_MIDDLE_LARGE_AND_ERRORCODE
   * - –
     - –
     - ``EC``
     - UPMIX_SERIES
   * - –
     - –
     - ``ED``
     - UPSCALING_AUTO_OFF_WITH_STATUS_DISABLE_REASON
   * - –
     - –
     - ``EE``
     - AUDIO_360_UPMIX_OPTIMIZATION
   * - –
     - –
     - ``EF``
     - AUDIO_360_UPMIX_HEADTRACKING

For v2 AUDIO the function byte is ``0xE1 + inquired type`` throughout.

.. _playback-and-audio-play-playback-control-volume-now-playing-call:

PLAY: playback control, volume, now playing, call
-------------------------------------------------

.. _playback-and-audio-inquired-types:

Inquired types
~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - v1
     - v2
   * - ``00`` NO_USE
     - ``01`` PLAYBACK_CONTROL_WITH_CALL_VOLUME_ADJUSTMENT
   * - ``01`` PLAYBACK_CONTROLLER
     - ``02`` PLAYBACK_CONTROL_WITH_CALL_VOLUME_ADJUSTMENT_AND_FUNCTION_CHANGE
   * -
     - ``03`` PLAYBACK_CONTROL_WITH_FUNCTION_CHANGE
   * -
     - ``20`` MUSIC_VOLUME, ``21`` CALL_VOLUME
   * -
     - ``30`` MUSIC_VOLUME_WITH_MUTE, ``31`` CALL_VOLUME_WITH_MUTE
   * -
     - ``40`` PLAY_MODE

v2 types ``01``–``03`` and ``40`` are "status" types (capability, status, control, metadata);
``20``/``21``/``30``/``31`` are parameter-only (no capability/status). Which volume types a device
uses follows from its function type: ``A1`` → ``01`` + ``20``/``21``; ``A2`` → ``01`` +
``30``/``31``; ``A3`` → ``02`` + ``20``/``21``; ``A4`` → ``03`` + ``20``.

.. _playback-and-audio-v1-messages-type-01:

v1 messages (type ``01``)
~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Layout
   * - PLAY_GET_CAPABILITY
     - ``A0 | 01``
   * - PLAY_RET_CAPABILITY
     - ``A1 | 01 | volumeSteps u8 | PlaybackControlType | MetaDataDisplayType``
   * - PLAY_GET_STATUS
     - ``A2 | 01``
   * - PLAY_RET_STATUS / PLAY_NTFY_STATUS
     - ``A3/A5 | 01 | CommonStatus | PlaybackStatus``
   * - PLAY_SET_STATUS
     - ``A4 | 01 | 00 (ENABLE) | PlaybackControl``
   * - PLAY_GET_PARAM
     - ``A6 | 01 | PlaybackDetailedDataType`` (3 bytes)
   * - PLAY_RET_PARAM (name)
     - ``A7 | 01 | detail (00–03, 10) | PlaybackNameStatus | len u8 | UTF-8[len]`` (len 0 →
       NOTHING; len > 128 read as 128)
   * - PLAY_RET_PARAM (volume)
     - ``A7 | 01 | 20 | volume u8``
   * - PLAY_SET_PARAM
     - ``A8 | 01 | 20 | volume u8``
   * - PLAY_NTFY_PARAM (volume)
     - ``A9 | 01 | 20 | volume u8``
   * - PLAY_NTFY_PARAM (changed)
     - ``A9 | 01 | detail`` (detail ``00`` TRACK_NAME or ``10`` PLAYER_NAME, no data)

On ``A9 | 01 | 00`` the app re-reads all four names with ``A6`` (50 ms delay on some devices). The
app ignores NTFY_PARAM for ALBUM/ARTIST/GENRE. The app requests TRACK/ALBUM/ARTIST/GENRE names;
PLAYER_NAME is defined but not requested.

.. _playback-and-audio-v2-messages:

v2 messages
~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Types
     - Layout
   * - PLAY_GET_CAPABILITY
     - 01 02 03 40
     - ``A0 | type``
   * - PLAY_RET_CAPABILITY
     - 01, 02
     - ``A1 | type | musicVolumeSteps u8 (≥1) | callVolumeSteps u8 (≥1)``
   * - PLAY_RET_CAPABILITY
     - 03
     - ``A1 | 03 | musicVolumeSteps u8 (≥1)``
   * - PLAY_RET_CAPABILITY
     - 40
     - ``A1 | 40 | n | n × PlayMode``
   * - PLAY_GET_STATUS
     - 01 02 03 40
     - ``A2 | type``
   * - PLAY_RET_STATUS / PLAY_NTFY_STATUS
     - 01
     - ``A3/A5 | 01 | EnableDisable | PlaybackStatus | MusicCallStatus`` (5 bytes)
   * -
     - 02
     - ``A3/A5 | 02 | EnableDisable | PlaybackStatus | MusicCallStatus | EnableDisable controls``
       (6)
   * -
     - 03
     - ``A3/A5 | 03 | EnableDisable | PlaybackStatus | EnableDisable controls`` (5)
   * -
     - 40
     - ``A3/A5 | 40 | EnableDisable``
   * - PLAY_SET_STATUS
     - 01 02 03
     - ``A4 | type | 00 (ENABLE) | PlaybackControl`` (control must be ``01`` PAUSE, ``02``
       TRACK_UP, ``03`` TRACK_DOWN or ``07`` PLAY)
   * - PLAY_GET_PARAM
     - all
     - ``A6 | type``
   * - PLAY_RET_PARAM / PLAY_NTFY_PARAM
     - 01 02 03
     - ``A7/A9 | type | 4 × (PlaybackNameStatus | len u8 (≤128) | UTF-8[len])`` = track, album,
       artist, genre
   * -
     - 20 21
     - ``A7/A9 | type | volume u8``
   * -
     - 30 31
     - ``A7/A9 | type | volume u8 | OnOffSettingValue mute`` (``00`` ON = muted)
   * -
     - 40
     - ``A7/A9 | 40 | PlayMode``
   * - PLAY_SET_PARAM
     - 20 21 30 31
     - ``A8 | type | volume u8`` (no mute byte)
   * -
     - 40
     - ``A8 | 40 | PlayMode``

Volume is ``0 .. steps-1``: the app's sliders use ``max = steps - 1`` and send the slider position.
Gadgetbridge accepts v1 volume ``0..30`` (31 steps) on hardware (commit 702651c11 "Sony
WH-1000XM3/WF-SP800N: Add volume setting").

Mute (types ``30``/``31``) is read-only in the app: the trailing byte is the mute flag (logged as
``MUTE``), the app shows a mute icon, and no message sets it (``A8`` has no mute byte).

"EnableDisable" at byte 2 of RET_STATUS is the function status; the trailing "controls"
EnableDisable reports whether playback controls are enabled.

.. _playback-and-audio-enums:

Enums
~~~~~

.. list-table::
   :header-rows: 1

   * - Enum
     - Values
   * - PlaybackControl (v1, v2)
     - ``00`` KEY_OFF, ``01`` PAUSE, ``02`` TRACK_UP, ``03`` TRACK_DOWN, ``04`` GROUP_UP, ``05``
       GROUP_DOWN, ``06`` STOP, ``07`` PLAY, ``08`` FAST_FORWARD, ``09`` FAST_REWIND
   * - PlaybackStatus (v1, v2)
     - ``00`` UNSETTLED, ``01`` PLAY, ``02`` PAUSE, ``03`` STOP
   * - PlaybackNameStatus (v1, v2)
     - ``00`` UNSETTLED, ``01`` NOTHING, ``02`` SETTLED
   * - MusicCallStatus (v2)
     - ``00`` MUSIC, ``01`` CALL
   * - PlayMode (v2)
     - ``00`` PLAY_MODE_OFF, ``01`` PLAY_FOLDER, ``02`` REPEAT_ALL, ``03`` REPEAT_FOLDER, ``04``
       REPEAT_TRACK, ``05`` SHUFFLE_ALL
   * - PlaybackDetailedDataType (v1)
     - ``00`` TRACK_NAME, ``01`` ALBUM_NAME, ``02`` ARTIST_NAME, ``03`` GENRE_NAME, ``10``
       PLAYER_NAME, ``20`` VOLUME
   * - PlaybackControlType (v1)
     - ``00`` NOT_SUPPORT, ``01`` PLAY_PAUSE_TRACKUP_TRACKDOWN
   * - MetaDataDisplayType (v1)
     - ``00`` NOT_SUPPORT, ``01`` TRACK_ALBUM_ARTIST_GENRE_PLAYER

All "OUT_OF_RANGE" values are ``FF``.

.. _playback-and-audio-v1-vs-v2:

v1 vs v2
~~~~~~~~

- v1 has one type and multiplexes metadata/volume through a sub-type byte
  (``PlaybackDetailedDataType``); v2 uses separate inquired types and returns all four names in one
  message.

- v2 adds call volume, mute, music/call status, a "controls enabled" flag, and play mode (speakers
  with USB playback).

- v1 metadata notifications are change hints; v2 notifications carry the names.

.. _playback-and-audio-audio-sound-quality-vs-connection-dsee-bgm-upmix-listening-options:

AUDIO: sound quality vs connection, DSEE, BGM, upmix, listening options
-----------------------------------------------------------------------

.. _playback-and-audio-inquired-types-1:

Inquired types
~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - v1
     - v2 (``*`` = inferred name)
   * - ``00`` NO_USE
     - ``00`` CONNECTION_MODE
   * - ``01`` CONNECTION_MODE
     - ``01*`` UPSCALING (DSEE, auto/off)
   * - ``02`` UPSCALING
     - ``02`` CONNECTION_MODE_WITH_LDAC_STATUS
   * -
     - ``03`` BGM_MODE
   * -
     - ``04`` UPMIX_CINEMA
   * -
     - ``05`` CONNECTION_MODE_CLASSIC_AUDIO_LE_AUDIO
   * -
     - ``06`` VOICE_CONTENTS
   * -
     - ``07`` SOUND_LEAKAGE_REDUCTION
   * -
     - ``08`` LISTENING_OPTION_ASSIGN_CUSTOMIZABLE
   * -
     - ``09`` BGM_MODE_AND_ERRORCODE
   * -
     - ``0A`` UPMIX_SERIES
   * -
     - ``0B*`` UPSCALING_AUTO_OFF_WITH_STATUS_DISABLE_REASON
   * -
     - ``0C*`` AUDIO_360_UPMIX_OPTIMIZATION
   * -
     - ``0D*`` AUDIO_360_UPMIX_HEADTRACKING

.. _playback-and-audio-v1-messages:

v1 messages
~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Type
     - Layout
   * - AUDIO_GET_CAPABILITY
     - 01 02
     - ``E0 | type``
   * - AUDIO_RET_CAPABILITY
     - 01
     - ``E1 | 01 | ConnectionModeSettingType``
   * -
     - 02
     - ``E1 | 02 | UpscalingType | UpscalingSettingType``
   * - AUDIO_GET_STATUS
     - 01 02
     - ``E2 | type``
   * - AUDIO_RET_STATUS / AUDIO_NTFY_STATUS
     - 01 02
     - ``E3/E5 | type | CommonStatus``
   * - AUDIO_GET_PARAM
     - 01 02
     - ``E6 | type``
   * - AUDIO_RET_PARAM / AUDIO_SET_PARAM / AUDIO_NTFY_PARAM
     - 01
     - ``E7/E8/E9 | 01 | 00 (SOUND_CONNECTION) | ConnectionModeSettingValue``
   * -
     - 02
     - ``E7/E8/E9 | 02 | 00 (AUTO_OFF) | UpscalingSettingValue``

.. _playback-and-audio-v2-messages-1:

v2 messages
~~~~~~~~~~~

GET_CAPABILITY / GET_STATUS / GET_PARAM: ``E0/E2/E6 | type``.

**AUDIO_RET_CAPABILITY (``E1``)** (``00`` and ``02`` are not handled):

.. list-table::
   :header-rows: 1

   * - Type
     - Layout
   * - 01, 0B
     - ``E1 | type | UpscalingType``
   * - 03, 09
     - ``E1 | type | n | n × AudioExclusiveFunctionType``
   * - 04, 06, 07
     - ``E1 | type | n | n × AudioExclusiveFunctionType``
   * - 05
     - ``E1 | 05 | n (≥2) | n × PriorMode | m | m × LDACExclusiveFeature``
   * - 08
     - ``E1 | 08 | ListeningOptionAssignFlexibility | n | n × (ListeningOptionAssignCustomizableItem | ListeningOptionAssignIsMandatory)``
   * - 0A
     - ``E1 | 0A | n | n × UpmixItemId | m | m × AudioExclusiveFunctionType``
   * - 0C
     - ``E1 | 0C | upmixTableNumber u8 | n | n × UpmixItemId``
   * - 0D
     - ``E1 | 0D | n | n × UpmixItemId``

The AudioExclusiveFunctionType lists name the functions that cannot run at the same time as this
one.

**AUDIO_RET_STATUS (``E3``) / AUDIO_NTFY_STATUS (``E5``)**:

.. list-table::
   :header-rows: 1

   * - Type
     - Layout
   * - 00
     - ``E3 | 00 | EnableDisable``
   * - 01, 0D
     - ``E3 | type | EnableDisable``
   * - 02, 05
     - ``E3 | type | EnableDisable enabled | EnableDisable (unnamed)``
   * - 03, 04, 06, 07
     - ``E3 | type | EnableDisable``
   * - 08
     - ``E3 | 08 | EnableDisable | OnOffSettingValue isAssigned``
   * - 09, 0B
     - ``E3 | type | EnableDisable | n | n × StatusErrorCodeType`` (disable reasons)
   * - 0A
     - ``E3 | 0A | EnableDisable | PreferredSoundEffect``
   * - 0C
     - ``E3 | 0C | EnableDisable | optimizeStatus u8``

**AUDIO_SET_STATUS (``E4``)**: only ``E4 | 0C | hrtfId u8 (0–127)``, sent from the 360 Reality
Audio sound-comparison setup. The app maps the comparison ID to ``hrtfId`` 0–32 with a fixed table
("7"→0, "134"→1, "154"→2, "42"→3, "133"→4, "56"→5, "69"→6, "72"→7, "87"→8, "99"→9, "94"→10,
"105"→11, "109"→12, "120"→13, "15"→14, "140"→15, "16"→16, "202"→17, "195"→18, "206"→19, "210"→20,
"211"→21, "213"→22, "228"→23, "234"→24, "246"→25, "247"→26, "252"→27, "260"→28, "264"→29, "58"→30,
"272"→31, "299"→32) and skips IDs not in the table; it sends only while ``optimizeStatus >= 0``.

Type ``0C`` status ``optimizeStatus`` is a signed byte ``-1..127``: the HRTF number in use, ``FF``
(-1) = none. Capability ``upmixTableNumber`` (u8) is only used for debug output.

**AUDIO_RET_PARAM (``E7``) / AUDIO_SET_PARAM (``E8``) / AUDIO_NTFY_PARAM (``E9``)**:

.. list-table::
   :header-rows: 1

   * - Type
     - RET / NTFY layout
     - SET layout
   * - 00, 02
     - ``| type | PriorMode``
     - same
   * - 01, 0B
     - ``| type | UpscalingTypeAutoOff``
     - same
   * - 03, 09
     - ``| type | OnOffSettingValue | RoomSize``
     - same
   * - 04
     - ``| 04 | OnOffSettingValue``
     - same
   * - 05
     - RET ``| 05 | PriorMode``; NTFY ``| 05 | PriorMode | SwitchingStream``
     - ``| 05 | PriorMode | EnableDisable``
   * - 06
     - ``| 06 | OnOffSettingValue``
     - same
   * - 07
     - ``| 07 | OnOffSettingValue``
     - same
   * - 08
     - ``| 08 | n | n × ListeningOptionAssignCustomizableItem``
     - same
   * - 0A
     - ``| 0A | UpmixItemId``
     - same
   * - 0C, 0D
     - ``| type | n | n × (UpmixItemId | OnOffSettingValue)``
     - ``| type | UpmixItemId | OnOffSettingValue`` (one entry)

The ``05`` SET's trailing EnableDisable is always sent as ENABLE. For ``02``/``05`` status, byte 2
is "enabled" and byte 3 is stored but no UI code reads it; the UI reads only byte 2 and the
PriorMode.

The app never sends ``E0 00`` or ``E0 02`` (it requests AUDIO capabilities for ``03``-``0A`` and
``01``, ``0B``-``0D``): ``00``/``02`` are enabled by function type ``E1``/``E3`` alone.

For type ``09`` the length check is ``length >= count + 3`` while the list starts at byte
4, so a list one byte short is accepted and truncated. The ``05`` NTFY's ``SwitchingStream`` tells
the app which stream the device is switching to.

.. _playback-and-audio-enums-1:

Enums
~~~~~

.. list-table::
   :header-rows: 1

   * - Enum
     - Values
   * - v1 ConnectionModeSettingType
     - ``00`` SOUND_CONNECTION
   * - v1 ConnectionModeSettingValue
     - ``00`` SOUND_QUALITY_PRIOR, ``01`` CONNECTION_QUALITY_PRIOR
   * - v2 PriorMode
     - ``00`` SOUND_QUALITY_PRIOR, ``01`` CONNECTION_QUALITY_PRIOR, ``02`` LOW_LATENCY_PRIOR_BETA
       (LE Audio only)
   * - UpscalingType
     - ``00`` DSEE_HX, ``01`` DSEE, ``02`` DSEE_HX_AI, ``03`` DSEE_ULTIMATE (v2 only)
   * - v1 UpscalingSettingType
     - ``00`` AUTO_OFF
   * - UpscalingSettingValue / UpscalingTypeAutoOff
     - ``00`` OFF, ``01`` AUTO (not inverted, v1 and v2)
   * - RoomSize (BGM)
     - ``00`` SMALL, ``01`` MIDDLE, ``02`` LARGE
   * - UpmixItemId
     - ``00`` NONE, ``01`` CINEMA, ``02`` GAME, ``03`` MUSIC
   * - PreferredSoundEffect
     - ``00`` MDR_UPMIX, ``01`` BRAVIA_3D_SURROUND
   * - SwitchingStream
     - ``00`` NONE, ``01`` LE_AUDIO, ``02`` CLASSIC_AUDIO
   * - LDACExclusiveFeature
     - ``00`` GATT_CONNECTABLE
   * - ListeningOptionAssignCustomizableItem
     - ``00`` STANDARD, ``01`` BGM, ``02`` UPMIX_CINEMA, ``03`` UPMIX_GAME, ``04`` UPMIX_MUSIC
   * - ListeningOptionAssignFlexibility
     - ``00`` FIXED, ``01`` FLEXIBLE
   * - ListeningOptionAssignIsMandatory
     - ``00`` MANDATORY, ``01`` NOT_MANDATORY
   * - StatusErrorCodeType
     - ``00`` CALLING, ``01`` DEMO_MODE, ``02`` LE_AUDIO_CONNECTED, ``03`` LE_AUDION_MUSIC_PLAYING
       (sic), ``04`` TANDEM_OVER_GATT_CONNECTED, ``05`` VOICE_UI_GOOGLE, ``06`` VOICE_UI_SONY,
       ``07`` VOICE_UI_TENCENT, ``08`` UPMIX_CINEMA, ``09`` UPMIX_GAME, ``0A`` UPMIX_MUSIC, ``0B``
       LISTENING_MODE_IS_NOT_STANDARD, ``FE`` OTHER
   * - AudioExclusiveFunctionType
     - ``00`` EQUALIZER, ``01`` DSEE, ``02`` HEAD_TRACKER, ``03`` LE_AUDIO, ``04`` IMMERSIVE_AUDIO,
       ``05`` SAR_OPTIMIZATION, ``06`` GOOGLE_ASSISTANT, ``07`` SPATIAL_AUDIO, ``08`` BGM_MODE,
       ``09`` UPMIX_CINEMA, ``0A`` SONY_VOICE_ASSISTANT, ``0B`` TENCENT_XIAOWEI, ``0C``
       VOICE_CONTENTS, ``0D`` SOUND_LEAKAGE_REDUCTION, ``0E`` BRAVIA_3D_SURROUND, ``0F``
       UPMIX_SERIES

.. _playback-and-audio-v1-vs-v2-1:

v1 vs v2
~~~~~~~~

- v1 parameters carry a "setting type" byte before the value (``00`` SOUND_CONNECTION / ``00``
  AUTO_OFF); v2 drops it.

- v2 adds ``PriorMode`` LOW_LATENCY (LE Audio), DSEE Ultimate, disable-reason lists,
  AUDIO_SET_STATUS, and all the listening-option effects (BGM, upmix, voice contents, sound leakage
  reduction, 360 upmix).

- 360 Reality Audio itself is not in this group; only the "360 upmix" options are.
  ``HEAD_TRACKER``, ``IMMERSIVE_AUDIO`` and ``SPATIAL_AUDIO`` appear here only as
  exclusive-function IDs.

.. _playback-and-audio-codec-and-dsee-indicators-common-group:

Codec and DSEE indicators (COMMON group)
----------------------------------------

Read-only indicators, listed because they report codec and upscaling state.

.. list-table::
   :header-rows: 1

   * - Gen
     - Message
     - Layout
   * - v1
     - COMMON_GET_AUDIO_CODEC
     - ``18 | 00``
   * - v1
     - COMMON_RET_AUDIO_CODEC / COMMON_NTFY_AUDIO_CODEC
     - ``19/1B | 00 | AudioCodec``
   * - v1
     - COMMON_GET_UPSCALING_EFFECT
     - ``14 | 00``
   * - v1
     - COMMON_RET_UPSCALING_EFFECT / COMMON_NTFY_UPSCALING_EFFECT
     - ``15/17 | 00 | UpscalingEffectType | UpscalingEffectStatus``
   * - v2
     - COMMON_GET_STATUS (codec)
     - ``12 | 02``
   * - v2
     - COMMON_RET_STATUS / COMMON_NTFY_STATUS (codec)
     - ``13/15 | 02 | AudioCodec``
   * - v2
     - COMMON_GET_STATUS (upscaling)
     - ``12 | 03``
   * - v2
     - COMMON_RET_STATUS / COMMON_NTFY_STATUS (upscaling)
     - ``13/15 | 03 | UpscalingEffectType | UpscalingEffectStatus``

``00`` is v1 ``FIXED_VALUE``; ``02``/``03`` are v2 AUDIO_CODEC / UPSCALING_EFFECT.

.. list-table::
   :header-rows: 1

   * - Enum
     - Values
   * - AudioCodec
     - ``00`` UNSETTLED, ``01`` SBC, ``02`` AAC, ``10`` LDAC, ``20`` APT_X, ``21`` APT_X_HD, ``30``
       LC3 (v2 only), ``FF`` OTHER (v2 OUT_OF_RANGE = ``FE``)
   * - UpscalingEffectType
     - ``00`` DSEE_HX, ``01`` DSEE, ``02`` DSEE_HX_AI, ``03`` DSEE_ULTIMATE (v2 only)
   * - UpscalingEffectStatus
     - ``00`` OFF, ``01`` VALID, ``02`` INVALID

.. _playback-and-audio-opt-nc-optimizer-atmospheric-pressure-sound-field-tv-sound-booster:

OPT: NC optimizer, atmospheric pressure, sound field, TV sound booster
----------------------------------------------------------------------

.. _playback-and-audio-inquired-types-2:

Inquired types
~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - v1
     - v2
   * - ``00`` NO_USE
     - ``00`` NC_OPTIMIZER_PERSONAL_BAROMETRIC
   * - ``01`` NC_OPTIMIZER
     - ``01`` NC_OPTIMIZER_PERSONAL
   * - ``02`` NC_MUSIC_OPTIMIZER (defined, never used)
     - ``02`` NC_OPTIMIZER_BAROMETRIC
   * -
     - ``30`` SOUND_FIELD_OPTIMIZATION
   * -
     - ``31`` TV_SOUND_BOOSTER

.. _playback-and-audio-v1-messages-type-01-1:

v1 messages (type ``01``)
~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Layout
   * - OPT_GET_CAPABILITY
     - ``80 | 01``
   * - OPT_RET_CAPABILITY
     - ``81 | 01 | optimizationTimeSec u8 | PersonalMeasureType | personalMeasureTimeSec u8 | BarometricMeasureType | barometricMeasureTimeSec u8``
   * - OPT_GET_STATUS
     - ``82 | 01``
   * - OPT_RET_STATUS / OPT_NTFY_STATUS
     - ``83/85 | 01 | CommonStatus | OptimizerStatus``
   * - OPT_SET_STATUS
     - ``84 | 01 | CommonStatus | OptimizerControl``
   * - OPT_GET_PARAM
     - ``86 | 01``
   * - OPT_RET_PARAM / OPT_NTFY_PARAM
     - ``87/89 | 01 | PersonalMeasureType | personalValue | BarometricMeasureType | barometricValue``

``personalValue`` / ``barometricValue`` are read as plain u8; their v1 enums are ``PersonalValue``
and ``BarometricPressureValue`` (below).

.. _playback-and-audio-v2-messages-2:

v2 messages
~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Types
     - Layout
   * - OPT_GET_CAPABILITY
     - all
     - ``80 | type``
   * - OPT_RET_CAPABILITY
     - 00
     - ``81 | 00 | optimizationTimeSec | personalMeasureTimeSec | barometricMeasureTimeSec`` (u8,
       each ≠ 0)
   * -
     - 01
     - ``81 | 01 | optimizationTimeSec | personalMeasureTimeSec``
   * -
     - 02
     - ``81 | 02 | optimizationTimeSec | barometricMeasureTimeSec``
   * -
     - 31
     - ``81 | 31 | n | n × OptExclusiveFunctionType``
   * - OPT_GET_STATUS
     - all
     - ``82 | type``
   * - OPT_RET_STATUS / OPT_NTFY_STATUS
     - 00 01 02
     - ``83/85 | type | EnableDisable | OptimizerStatus``
   * -
     - 30
     - ``83/85 | 30 | EnableDisable | OptExclusiveFunctionType`` ("description")
   * -
     - 31
     - ``83/85 | 31 | EnableDisable | AdjustSynchronizationStatus``
   * - OPT_SET_STATUS
     - 00 01 02
     - ``84 | type | 00 (ENABLE) | OptimizerControl``
   * - OPT_GET_PARAM
     - all
     - ``86 | type``
   * - OPT_RET_PARAM / OPT_NTFY_PARAM
     - 00
     - ``87/89 | 00 | PersonalValue | BarometricPressure``
   * -
     - 01
     - ``87/89 | 01 | PersonalValue``
   * -
     - 02
     - ``87/89 | 02 | BarometricPressure``
   * -
     - 30
     - ``87/89 | 30 | OnOffSettingValue``
   * -
     - 31
     - ``87/89 | 31 | OnOffSettingValue | AdjustSynchronizationValue``
   * - OPT_SET_PARAM
     - 30
     - ``88 | 30 | OnOffSettingValue``
   * -
     - 31
     - ``88 | 31 | OnOffSettingValue | AdjustSynchronizationValue``

NC optimizer flow:

1. On opening the screen, with the function enabled and status IDLE or OPTIMIZER_END, the app sends
   ``84 | type | 00 | 01`` START. A stale OPTIMIZER_END is ignored until IDLE or a progress status
   arrives.

2. NTFY_STATUS ``01`` IN_PROGRESS_OF_PERSONAL, ``02`` IN_PROGRESS_OF_BAROMETRIC_PRESSURE (treated
   as OPTIMIZING when barometric is unsupported), ``10`` OPTIMIZING drive the screens.

3. ``11`` OPTIMIZER_END → completed; IDLE while running ends the screen. The measured values come
   from the param (PersonalValue MEASURED, BarometricPressure in atm).

4. Back/cancel before completion sends ``84 | type | 00 | 00`` CANCEL once.

Capability times are progress-animation durations, ``seconds × 1000`` ms per phase:
``personalMeasureTimeSec``, ``barometricMeasureTimeSec``, ``optimizationTimeSec``; the app has no
timeout.

Type ``30`` (sound field optimization) has no capability request: the app only fetches status and
param, and sends OPT_GET_CAPABILITY only for ``00``-``02`` and ``31``. Type ``31`` (TV sound
booster): AdjustSynchronizationStatus ENABLE allows changing the delay ("Adjust synchronization
with TV audio", 0–50 ms); the delay row is enabled only when the function is enabled, the booster
is ON and this status is ENABLE. There is no SET_STATUS for ``31``.

.. _playback-and-audio-enums-2:

Enums
~~~~~

.. list-table::
   :header-rows: 1

   * - Enum
     - Values
   * - OptimizerControl
     - ``00`` CANCEL, ``01`` START
   * - OptimizerStatus
     - ``00`` IDLE, ``01`` IN_PROGRESS_OF_PERSONAL, ``02`` IN_PROGRESS_OF_BAROMETRIC_PRESSURE,
       ``10`` OPTIMIZING, ``11`` OPTIMIZER_END
   * - v1 PersonalMeasureType
     - ``00`` NOT_SUPPORT, ``01`` PERSONAL
   * - v1 BarometricMeasureType
     - ``00`` NOT_SUPPORT, ``01`` BAROMETRIC_PRESSURE
   * - PersonalValue
     - ``00`` UNMEASURED, ``01`` MEASURED
   * - BarometricPressure(Value)
     - ``00`` UNMEASURED, ``07`` 0.7 atm, ``08`` 0.8, ``09`` 0.9, ``0A`` 1.0
   * - AdjustSynchronizationStatus
     - ``00`` ENABLE, ``01`` DISABLE
   * - AdjustSynchronizationValue
     - ``00`` 0 ms, ``01`` 10 ms, ``02`` 20 ms, ``03`` 30 ms, ``04`` 40 ms, ``05`` 50 ms
   * - OptExclusiveFunctionType
     - ``00`` NONE, ``01`` SOUND_EFFECT_CUSTOM, ``02`` SOUND_FIELD_OPTIMIZATION, ``03`` STAMINA,
       ``04`` STEREO_PAIR, ``05`` TV_SOUND_BOOSTER, ``06`` PARTY_CONNECT, ``07`` HANDSFREE, ``08``
       PARTY_CHAIN_TRANSMITTER, ``09`` PARTY_CHAIN_RECEIVER, ``0A`` AURACAST_TRANSMITTER, ``0B``
       AURACAST_RECEIVER

.. _playback-and-audio-v1-vs-v2-2:

v1 vs v2
~~~~~~~~

v1 has one type and announces personal/barometric support inside the capability and parameters
(``*MeasureType`` bytes); v2 splits these into three inquired types and drops the measure-type
bytes. v2 adds sound field optimization and TV sound booster (speakers) and ``OPT_SET_PARAM``.

.. _playback-and-audio-vpt-v1-only-virtual-surround-and-sound-position:

VPT (v1 only): virtual surround and sound position
--------------------------------------------------

Inquired types: ``00`` NO_USE, ``01`` VPT, ``02`` SOUND_POSITION.

.. list-table::
   :header-rows: 1

   * - Message
     - Type
     - Layout
   * - VPT_GET_CAPABILITY
     - 01 02
     - ``40 | type | DisplayLanguage`` (3 bytes)
   * - VPT_RET_CAPABILITY
     - 01
     - ``41 | 01 | n | n × (VptPresetId | len u8 | UTF-8[len])`` (preset names)
   * -
     - 02
     - ``41 | 02 | SoundPositionType``
   * - VPT_GET_STATUS
     - 01 02
     - ``42 | type``
   * - VPT_RET_STATUS / VPT_NTFY_STATUS
     - 01 02
     - ``43/45 | type | CommonStatus`` (NTFY: out-of-range read as ENABLE)
   * - VPT_GET_PARAM
     - 01 02
     - ``46 | type``
   * - VPT_RET_PARAM / VPT_SET_PARAM / VPT_NTFY_PARAM
     - 01
     - ``47/48/49 | 01 | VptPresetId``
   * -
     - 02
     - ``47/48/49 | 02 | SoundPositionPresetId``

Preset name length > 128 is treated as 0. ``DisplayLanguage`` is the ``MdrLanguage`` table in
:doc:`voice-guidance.md <voice-guidance>` (language for the preset names).

.. list-table::
   :header-rows: 1

   * - Enum
     - Values
   * - VptPresetId
     - ``00`` OFF, ``01`` OUTDOOR_FESTIVAL, ``02`` ARENA, ``03`` CONCERT_HALL, ``04`` CLUB,
       ``05``–``0F`` reserved
   * - SoundPositionType
     - ``00`` NO_USE, ``01`` TYPE1
   * - SoundPositionPresetId
     - ``00`` OFF, ``01`` FRONT_LEFT, ``02`` FRONT_RIGHT, ``03`` FRONT, ``11`` REAR_LEFT, ``12``
       REAR_RIGHT

.. _playback-and-audio-sports-v1-only-training-mode:

SPORTS (v1 only): training mode
-------------------------------

Inquired types: ``00`` NO_USE, ``01`` TRAINING_MODE. Feature: Quick Sound / training mode. From the
payloads, training mode holds its own NC/ASM and EQ settings, separate from the normal ones.

.. list-table::
   :header-rows: 1

   * - Message
     - Layout
   * - SPORTS_GET_CAPABILITY
     - ``B0 | 01``
   * - SPORTS_RET_CAPABILITY
     - ``B1 | 01 | CommonOnOffSettingType (00) | TrainingModeAvailableEffectType``
   * - SPORTS_GET_STATUS
     - ``B2 | 01``
   * - SPORTS_RET_STATUS / SPORTS_NTFY_STATUS
     - ``B3/B5 | 01 | CommonStatus``
   * - SPORTS_GET_PARAM
     - ``B6 | 01``
   * - SPORTS_RET_PARAM / SPORTS_SET_PARAM / SPORTS_NTFY_PARAM
     - ``B7/B8/B9 | 01 | 00 (ON_OFF) | CommonOnOffSettingValue (00 OFF, 01 ON)``
   * - SPORTS_GET_EXTENDED_PARAM
     - ``BA | 01 | TrainingModeExParameterType``
   * - SPORTS_RET/SET/NTFY_EXTENDED_PARAM
     - ``BB/BC/BD | 01 | TrainingModeExParameterType | data``

Extended-parameter ``data``:

.. list-table::
   :header-rows: 1

   * - ExParameterType
     - data
   * - ``01`` RESET_SETTINGS
     - none
   * - ``10`` NCASM_SETTINGS, ``11`` NCASM_ACTUAL_EFFECTS
     - ``NcAsmEffect | NcAsmSettingType | ncValue u8 | AsmSettingType | AsmId | asmLevel u8``
   * - ``12`` ASM_SETTINGS, ``13`` ASM_ACTUAL_EFFECTS
     - ``NcAsmEffect | AsmSettingType | AsmId | asmLevel u8``
   * - ``20`` PRESET_EQ_SETTINGS, ``21`` PRESET_EQ_ACTUAL_EFFECTS
     - ``EqPresetId | n | n × level`` (app writes n = 0)

.. list-table::
   :header-rows: 1

   * - Enum
     - Values
   * - TrainingModeAvailableEffectType
     - ``00`` NO_USE, ``01`` TYPE1 (NC/ASM + EQ), ``02`` TYPE2 (ASM-only + EQ)
   * - TrainingModeExParameterType
     - ``00`` NO_USE, ``01`` RESET_SETTINGS, ``10`` NCASM_SETTINGS, ``11`` NCASM_ACTUAL_EFFECTS,
       ``12`` ASM_SETTINGS, ``13`` ASM_ACTUAL_EFFECTS, ``20`` PRESET_EQ_SETTINGS, ``21``
       PRESET_EQ_ACTUAL_EFFECTS
   * - NcAsmEffect
     - ``00`` OFF, ``01`` ON, ``10`` ADJUSTMENT_IN_PROGRESS, ``11`` ADJUSTMENT_COMPLETION
   * - NcAsmSettingType
     - ``00`` ON_OFF, ``01`` LEVEL_ADJUSTMENT, ``02`` DUAL_SINGLE_OFF
   * - AsmSettingType
     - ``00`` ON_OFF, ``01`` LEVEL_ADJUSTMENT
   * - AsmId
     - ``00`` NORMAL, ``01`` VOICE
   * - EqPresetId
     - ``00`` OFF … see the EQ documentation

Training-mode levels use the main EQ encoding, unsigned ``0 .. steps-1`` with the main EQ's steps
and band info: Clear Bass is shown as ``level - (steps - 1) / 2`` with ``steps`` from the main EQ
feature. The app sends only the preset, ``n = 0``.

The SYSTEM_RET_EXTENDED_PARAM message (smart talking mode) builds itself with the
``SPORTS_RET_EXTENDED_PARAM`` opcode (``0xBB``) although it is registered for ``0xFB``; it is only
parsed, never sent, so the wrong opcode has no effect on the wire.

.. _playback-and-audio-hardware-verification:

Hardware verification
---------------------

Send in a ``DATA_MDR`` (``0x0C``) frame (:doc:`transport.md <transport>`). These depend on firmware
only: the app either never sends the message or stores the field without reading it.

.. list-table::
   :header-rows: 1

   * - What
     - Send
     - Outcome → meaning
   * - v2 AUDIO ``02``/``05`` status byte 3
     - ``E2 02`` (or ``E2 05``) with LDAC in use, then with AAC/SBC (for ``05``: classic, then LE
       Audio)
     - byte 3 of ``E3 …`` follows the codec → "LDAC in use"; follows the link → "LE Audio
       active/switchable"; constant → reserved
   * - v2 AUDIO ``05`` SET byte 3
     - ``E8 05 01 01`` (CONNECTION_QUALITY, DISABLE) vs ``E8 05 01 00``
     - ``E9 05 …`` and status differ → the byte gates the switch; identical → ignored
   * - v2 AUDIO ``00``/``02`` capability
     - ``E0 00``, ``E0 02``
     - ``E1 00 …`` / ``E1 02 …`` → layout to document; no reply or error → not implemented
   * - v2 AUDIO ``0C`` ``upmixTableNumber``
     - ``E0 0C`` on two firmware versions or models
     - value changes with the HRTF table set → table version; constant → model constant
   * - v2 OPT ``30`` capability
     - ``80 30``
     - ``81 30 …`` → layout to document; no reply → none
   * - v1 PLAY ``PLAYER_NAME``
     - ``A6 01 10``
     - ``A7 01 10 status len name`` → supported; no reply / ``01`` NOTHING → not
