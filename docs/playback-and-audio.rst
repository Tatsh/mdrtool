.. _playback-and-audio-playback-audio-and-optimizer-play-audio-opt-vpt-sports:

Playback, audio and optimizer (PLAY, AUDIO, OPT, VPT, SPORTS)
=============================================================

Unverified against hardware; read from Sound Connect 13.4.0. Class names are the obfuscated ones in
that build. All of these groups are in **command table 1** (``DATA_MDR``, ``0x0C``). Notation
below: ``opcode | field | field …``, one byte per field unless a size is given, hex values.
``type`` = inquired type.

Message classes:

.. list-table::
   :header-rows: 1

   * - Group
     - v1 (Java)
     - v1 (KMP)
     - v2 (Java)
     - v2 (KMP)
   * - PLAY
     - ``em0`` (``v``, ``j2``, ``x``, ``l2``, ``l3``, ``d1``, ``w``, ``k2``, ``k3``, ``c1``) +
       payloads ``gm0/d0``, ``e0``, ``f0``
     - –
     - ``hn0`` (+ name element ``in0/a``)
     - –
   * - AUDIO
     - ``em0`` (``b``, ``p1``, ``e``, ``s1``, ``r0``, ``d``, ``r1``, ``e3``, ``q0``) + ``gm0/j``,
       ``y0``
     - ``ai0`` (upscaling)
     - ``qm0`` (+ ``rm0/a``)
     - ``mi0`` (upscaling, 360 upmix)
   * - OPT
     - ``em0`` (``s``, ``g2``, ``u``, ``i2``, ``j3``, ``b1``, ``t``, ``h2``, ``a1``)
     - ``ei0``
     - ``gn0``
     - ``si0``
   * - VPT
     - ``em0`` (``l0``, ``z2``, ``n0``, ``b3``, ``n1``, ``m0``, ``a3``, ``t3``, ``m1``) +
       ``gm0/b1``, ``i0``, ``d1``
     - –
     - – (``0x40`` is LEA in v2)
     - –
   * - SPORTS
     - ``em0`` (``a0``, ``o2``, ``d0``, ``r2``, ``g1``, ``c0``, ``q2``, ``p3``, ``f1``, ``b0``,
       ``p2``, ``o3``, ``e1``) + ``gm0/l0``, ``p0``, ``q0``, ``r0``
     - –
     - – (``0xB0`` is SAR_AUTO_PLAY in v2)
     - –

.. _playback-and-audio-opcodes:

Opcodes
-------

From ``v{1,2}/table1/Command.java``. "–" = opcode does not exist in that table.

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
   * - v2 ``EnableDisable`` (``ProtocolEnableDisable``)
     - ``00`` ENABLE, ``01`` DISABLE
     -
   * - v2 ``OnOffSettingValue`` (``ProtocolOnOff``)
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

v1 ``tandemfamily.message.mdr.v1.table1.param.FunctionType``; v2 ``mdr.v2.FunctionType`` (table 1
entries). The app instantiates a feature only when the device lists the function (``a60/f``).

.. list-table::
   :header-rows: 1

   * - v1 byte
     - v1 name
     - v2 byte
     - v2 name
     - App feature class
   * - ``12``
     - UPSCALING_INDICATOR
     - ``13``
     - UPSCALING_INDICATOR
     - COMMON group, see below
   * - ``13``
     - CODEC_INDICATOR
     - ``12``
     - CODEC_INDICATOR
     - COMMON group, see below
   * - ``41``
     - VPT
     - –
     - –
     - ``j40`` (``VptPresetId``)
   * - ``42``
     - SOUND_POSITION
     - –
     - –
     - ``s50`` (``SoundPosPresetId``)
   * - ``81``
     - NC_OPTIMIZER
     - ``80`` / ``81`` / ``82``
     - NC_OPTIMIZER_PERSONAL_BAROMETRIC / _PERSONAL / _BAROMETRIC
     - ``v20.a``; KMP ``V1/V2NcOptimizerRepository``
   * - –
     - –
     - ``83``
     - SOUND_FIELD_OPTIMIZATION
     - KMP ``V2SoundFieldOptimizationRepository``
   * - –
     - –
     - ``84``
     - TV_SOUND_BOOSTER
     - ``r40.c``
   * - ``A1``
     - PLAYBACK_CONTROLLER
     - ``A1``
     - PLAYBACK_CONTROLLER_WITH_CALL_VOLUME_ADJUSTMENT
     - v1 ``y20/b``, ``y20/c``; v2 ``z20/f``, ``z20/i``
   * - –
     - –
     - ``A2``
     - PLAYBACK_CONTROLLER_WITH_CALL_VOLUME_ADJUSTMENT_AND_MUTE
     - ``z20/e``, ``z20/i``
   * - –
     - –
     - ``A3``
     - PLAYBACK_CONTROLLER_WITH_CALL_VOLUME_ADJUSTMENT_AND_FUNCTION_CHANGE
     - ``z20/d``, ``z20/i``
   * - –
     - –
     - ``A4``
     - PLAYBACK_CONTROLLER_WITH_FUNCTION_CHANGE
     - ``z20/h``, ``z20/j``
   * - –
     - –
     - table 2 ``FB``
     - USB_BROWSER (gates PLAY_MODE)
     - ``z20/a``, ``z20/b``
   * - ``B1``
     - TRAINING_MODE
     - –
     - –
     - ``o40/d``, ``p40/d`` (Quick Sound / training mode)
   * - ``E1``
     - CONNECTION_MODE
     - ``E1``
     - CONNECTION_MODE_SOUND_QUALITY_CONNECTION_QUALITY
     - v1 ``s00``; v2 ``t00/f``, ``t00/g``
   * - ``E2``
     - UPSCALING
     - ``E2``
     - UPSCALING_AUTO_OFF
     - KMP ``V1UpscalingRepository`` / ``V2UpscalingRepository(type 1)`` (``og0/b``)
   * - –
     - –
     - ``E3``
     - CONNECTION_MODE\_…_WITH_LDAC_STATUS\_…
     - ``t00/h``, ``t00/i``
   * - –
     - –
     - ``E4``
     - BGM_MODE_SMALL_MIDDLE_LARGE
     - ``g00/a``, ``f00/d``
   * - –
     - –
     - ``E5``
     - UPMIX_CINEMA
     - ``v40/a``, ``v40/b``
   * - –
     - –
     - ``E6``
     - LISTENING_OPTION (UI umbrella, no inquired type)
     - ``feature.listeningoption``
   * - –
     - –
     - ``E7``
     - CONNECTION_MODE_CLASSIC_AUDIO_LE_AUDIO
     - ``t00/c``, ``t00/e``
   * - –
     - –
     - ``E8``
     - VOICE_CONTENTS
     - ``n50/a``, ``n50/b``
   * - –
     - –
     - ``E9``
     - SOUND_LEAKAGE_REDUCTION
     - ``h40/a``, ``h40/b``
   * - –
     - –
     - ``EA``
     - LISTENING_OPTION_ASSIGN_CUSTOMIZABLE
     - ``k20/a``, ``k20/b``
   * - –
     - –
     - ``EB``
     - BGM_MODE_SMALL_MIDDLE_LARGE_AND_ERRORCODE
     - ``g00/a`` (error-code flag)
   * - –
     - –
     - ``EC``
     - UPMIX_SERIES
     - ``x40/a``, ``x40/b``
   * - –
     - –
     - ``ED``
     - UPSCALING_AUTO_OFF_WITH_STATUS_DISABLE_REASON
     - KMP ``V2UpscalingRepository(type 11)``
   * - –
     - –
     - ``EE``
     - AUDIO_360_UPMIX_OPTIMIZATION
     - KMP ``V2Audio360UpmixOptimizationRepository``
   * - –
     - –
     - ``EF``
     - AUDIO_360_UPMIX_HEADTRACKING
     - KMP ``V2Audio360UpmixHeadTrackingRepository``

For v2 AUDIO the function byte is ``0xE1 + inquired type`` throughout; this is how the R8-removed
inquired types ``01``, ``0B``, ``0C``, ``0D`` were matched to the KMP messages (``mi0``), which
hard-code them.

.. _playback-and-audio-play-playback-control-volume-now-playing-call:

PLAY: playback control, volume, now playing, call
-------------------------------------------------

.. _playback-and-audio-inquired-types:

Inquired types
~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - v1 (``PlayInquiredType``)
     - v2 (``playback.param.PlayInquiredType``)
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
``30``/``31``; ``A3`` → ``02`` + ``20``/``21``; ``A4`` → ``03`` + ``20`` (``z20/f``, ``z20/e``,
``z20/d``, ``z20/h``).

.. _playback-and-audio-v1-messages-type-01:

v1 messages (type ``01``)
~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Layout
     - Class
   * - PLAY_GET_CAPABILITY
     - ``A0 | 01``
     - ``em0/v``
   * - PLAY_RET_CAPABILITY
     - ``A1 | 01 | volumeSteps u8 | PlaybackControlType | MetaDataDisplayType``
     - ``em0/j2``; ``fv/a.o`` stores volumeSteps (``DeviceCapabilityTableset1Builder.e0``, checked
       "volume step out of range")
   * - PLAY_GET_STATUS
     - ``A2 | 01``
     - ``em0/x``
   * - PLAY_RET_STATUS / PLAY_NTFY_STATUS
     - ``A3/A5 | 01 | CommonStatus | PlaybackStatus``
     - ``em0/l2``, ``em0/d1``
   * - PLAY_SET_STATUS
     - ``A4 | 01 | 00 (ENABLE) | PlaybackControl``
     - ``em0/l3`` (status always ENABLE), sent by ``y20/c``
   * - PLAY_GET_PARAM
     - ``A6 | 01 | PlaybackDetailedDataType`` (3 bytes)
     - ``em0/w``
   * - PLAY_RET_PARAM (name)
     - ``A7 | 01 | detail (00–03, 10) | PlaybackNameStatus | len u8 | UTF-8[len]``
     - ``em0/k2``, ``gm0/d0`` (len 0 → NOTHING; len > 128 read as 128)
   * - PLAY_RET_PARAM (volume)
     - ``A7 | 01 | 20 | volume u8``
     - ``em0/k2``, ``gm0/f0``
   * - PLAY_SET_PARAM
     - ``A8 | 01 | 20 | volume u8``
     - ``em0/k3`` + ``gm0/f0``, sent by ``y20/c``
   * - PLAY_NTFY_PARAM (volume)
     - ``A9 | 01 | 20 | volume u8``
     - ``em0/c1``, ``gm0/f0``
   * - PLAY_NTFY_PARAM (changed)
     - ``A9 | 01 | detail`` (detail ``00`` TRACK_NAME or ``10`` PLAYER_NAME, no data)
     - ``em0/c1``, ``gm0/e0``

On ``A9 | 01 | 00`` the app re-reads all four names with ``A6`` (``y20/b``, 50 ms delay on some
devices). ``em0/c1`` ignores NTFY_PARAM for ALBUM/ARTIST/GENRE. The app requests
TRACK/ALBUM/ARTIST/GENRE names (``y20/b``); PLAYER_NAME is defined but not requested.

.. _playback-and-audio-v2-messages:

v2 messages
~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Types
     - Layout
     - Class
   * - PLAY_GET_CAPABILITY
     - 01 02 03 40
     - ``A0 | type``
     - ``hn0/a``
   * - PLAY_RET_CAPABILITY
     - 01, 02
     - ``A1 | type | musicVolumeSteps u8 (≥1) | callVolumeSteps u8 (≥1)``
     - ``hn0/p``; ``hv/a.C`` → builder ``o0`` (music), ``w`` (call)
   * - PLAY_RET_CAPABILITY
     - 03
     - ``A1 | 03 | musicVolumeSteps u8 (≥1)``
     - ``hn0/q``, ``hv/a.D``
   * - PLAY_RET_CAPABILITY
     - 40
     - ``A1 | 40 | n | n × PlayMode``
     - ``hn0/o``, ``hv/a`` → ``w0``
   * - PLAY_GET_STATUS
     - 01 02 03 40
     - ``A2 | type``
     - ``hn0/c``
   * - PLAY_RET_STATUS / PLAY_NTFY_STATUS
     - 01
     - ``A3/A5 | 01 | EnableDisable | PlaybackStatus | MusicCallStatus`` (5 bytes)
     - ``hn0/a0``, ``hn0/m``
   * -
     - 02
     - ``A3/A5 | 02 | EnableDisable | PlaybackStatus | MusicCallStatus | EnableDisable controls``
       (6)
     - ``hn0/y``, ``hn0/k``
   * -
     - 03
     - ``A3/A5 | 03 | EnableDisable | PlaybackStatus | EnableDisable controls`` (5)
     - ``hn0/z``, ``hn0/l``
   * -
     - 40
     - ``A3/A5 | 40 | EnableDisable``
     - ``hn0/x``, ``hn0/j``
   * - PLAY_SET_STATUS
     - 01 02 03
     - ``A4 | type | 00 (ENABLE) | PlaybackControl``
     - ``hn0/f0``: byte 2 must be ENABLE; control must be ``01`` PAUSE, ``02`` TRACK_UP, ``03``
       TRACK_DOWN or ``07`` PLAY
   * - PLAY_GET_PARAM
     - all
     - ``A6 | type``
     - ``hn0/b``
   * - PLAY_RET_PARAM / PLAY_NTFY_PARAM
     - 01 02 03
     - ``A7/A9 | type | 4 × (PlaybackNameStatus | len u8 (≤128) | UTF-8[len])`` = track, album,
       artist, genre
     - ``hn0/t``, ``hn0/f``, element ``in0/a`` + ``v2.table1.e``; order from ``z20/f`` →
       ``playbackcontroller.n``
   * -
     - 20 21
     - ``A7/A9 | type | volume u8``
     - ``hn0/u``, ``hn0/g``
   * -
     - 30 31
     - ``A7/A9 | type | volume u8 | OnOffSettingValue mute`` (``00`` ON = muted)
     - ``hn0/v``, ``hn0/h``; ``z20/e``
   * -
     - 40
     - ``A7/A9 | 40 | PlayMode``
     - ``hn0/s``, ``hn0/e``
   * - PLAY_SET_PARAM
     - 20 21 30 31
     - ``A8 | type | volume u8`` (no mute byte)
     - ``hn0/d0``; ``z20/i``
   * -
     - 40
     - ``A8 | 40 | PlayMode``
     - ``hn0/c0``; ``z20/b``

Volume is ``0 .. steps-1``: the app's sliders use ``max = steps - 1`` and send the slider position
(v2 music/call ``playbackcontrol/y0.L0``, ``setMax(tVar.f() - 1)`` / ``setMax(tVar.m() - 1)``, also
``n0``, ``n1``, ``MiniPlayerView``; v1 ``b0``, ``setMax(h() - 1)``). Gadgetbridge accepts v1 volume
``0..30`` (31 steps) on hardware (``SonyProtocolImplV1.handleVolume``, commit 702651c11 "Sony
WH-1000XM3/WF-SP800N: Add volume setting").

Mute (types ``30``/``31``) is read-only in the app: ``z20/e`` stores the trailing byte as the mute
flag (logged as ``SettingItem$AudioVolume.MUTE``), ``n0.Q0`` shows the
``a_mdr_playback_type2_status_mute`` icon, and no message sets it (``A8`` has no mute byte,
``z20/i``; ``n0`` has only play/pause, next and previous listeners).

"EnableDisable" at byte 2 of RET_STATUS is the function status (``z20/f``: first constructor
argument of ``playbackcontroller.n``); the trailing "controls" EnableDisable is
``PlaybackControlStatusEnabled`` (``playbackcontroller.p``/``j`` toString).

.. _playback-and-audio-enums:

Enums
~~~~~

.. list-table::
   :header-rows: 1

   * - Enum
     - Values
     - Class
   * - PlaybackControl (v1, v2)
     - ``00`` KEY_OFF, ``01`` PAUSE, ``02`` TRACK_UP, ``03`` TRACK_DOWN, ``04`` GROUP_UP, ``05``
       GROUP_DOWN, ``06`` STOP, ``07`` PLAY, ``08`` FAST_FORWARD, ``09`` FAST_REWIND
     - ``PlaybackControl``
   * - PlaybackStatus (v1, v2)
     - ``00`` UNSETTLED, ``01`` PLAY, ``02`` PAUSE, ``03`` STOP
     -
   * - PlaybackNameStatus (v1, v2)
     - ``00`` UNSETTLED, ``01`` NOTHING, ``02`` SETTLED
     -
   * - MusicCallStatus (v2)
     - ``00`` MUSIC, ``01`` CALL
     -
   * - PlayMode (v2)
     - ``00`` PLAY_MODE_OFF, ``01`` PLAY_FOLDER, ``02`` REPEAT_ALL, ``03`` REPEAT_FOLDER, ``04``
       REPEAT_TRACK, ``05`` SHUFFLE_ALL
     -
   * - PlaybackDetailedDataType (v1)
     - ``00`` TRACK_NAME, ``01`` ALBUM_NAME, ``02`` ARTIST_NAME, ``03`` GENRE_NAME, ``10``
       PLAYER_NAME, ``20`` VOLUME
     - ``PLAYER_NAME`` is ``BSON.NUMBER_INT``
   * - PlaybackControlType (v1)
     - ``00`` NOT_SUPPORT, ``01`` PLAY_PAUSE_TRACKUP_TRACKDOWN
     -
   * - MetaDataDisplayType (v1)
     - ``00`` NOT_SUPPORT, ``01`` TRACK_ALBUM_ARTIST_GENRE_PLAYER
     -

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

   * - v1 (``AudioInquiredType``)
     - v2 (``audio.param.AudioInquiredType``; ``*`` = R8-removed, from KMP)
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
     - Class
   * - AUDIO_GET_CAPABILITY
     - 01 02
     - ``E0 | type``
     - ``em0/b``, ``ai0/b``
   * - AUDIO_RET_CAPABILITY
     - 01
     - ``E1 | 01 | ConnectionModeSettingType``
     - ``em0/p1.c``
   * -
     - 02
     - ``E1 | 02 | UpscalingType | UpscalingSettingType``
     - ``em0/p1.d``, ``ai0/l``
   * - AUDIO_GET_STATUS
     - 01 02
     - ``E2 | type``
     - ``em0/e``, ``ai0/f``
   * - AUDIO_RET_STATUS / AUDIO_NTFY_STATUS
     - 01 02
     - ``E3/E5 | type | CommonStatus``
     - ``em0/s1``, ``em0/r0``, ``ai0/p``, ``ai0/j``
   * - AUDIO_GET_PARAM
     - 01 02
     - ``E6 | type``
     - ``em0/d``, ``ai0/d``
   * - AUDIO_RET_PARAM / AUDIO_SET_PARAM / AUDIO_NTFY_PARAM
     - 01
     - ``E7/E8/E9 | 01 | 00 (SOUND_CONNECTION) | ConnectionModeSettingValue``
     - ``em0/r1``, ``e3``, ``q0`` + ``gm0/j``; set by ``s00/b``
   * -
     - 02
     - ``E7/E8/E9 | 02 | 00 (AUTO_OFF) | UpscalingSettingValue``
     - ``gm0/y0``; ``ai0/n``, ``ai0/r``, ``ai0/h``

.. _playback-and-audio-v2-messages-1:

v2 messages
~~~~~~~~~~~

GET_CAPABILITY / GET_STATUS / GET_PARAM: ``E0/E2/E6 | type`` (``qm0/a``, ``qm0/c``, ``qm0/b``; KMP
``mi0/p``, ``x``, ``t`` for ``01``, ``o``, ``w``, ``s`` for ``0B``, ``h``, ``l``, ``j`` for ``0C``,
``b``, ``f``, ``d`` for ``0D``).

**AUDIO_RET_CAPABILITY (``E1``)** (``qm0/v`` dispatch; ``00`` and ``02`` have no parser, ``qm0/v``
throws):

.. list-table::
   :header-rows: 1

   * - Type
     - Layout
     - Class
   * - 01, 0B
     - ``E1 | type | UpscalingType``
     - ``mi0/d1``, ``mi0/c1``
   * - 03, 09
     - ``E1 | type | n | n × AudioExclusiveFunctionType``
     - ``qm0/w``
   * - 04, 06, 07
     - ``E1 | type | n | n × AudioExclusiveFunctionType``
     - ``qm0/a0``, ``c0``, ``z``
   * - 05
     - ``E1 | 05 | n (≥2) | n × PriorMode | m | m × LDACExclusiveFeature``
     - ``qm0/x``
   * - 08
     - ``E1 | 08 | ListeningOptionAssignFlexibility | n | n × (ListeningOptionAssignCustomizableItem | ListeningOptionAssignIsMandatory)``
     - ``qm0/y``
   * - 0A
     - ``E1 | 0A | n | n × UpmixItemId | m | m × AudioExclusiveFunctionType``
     - ``qm0/b0``
   * - 0C
     - ``E1 | 0C | upmixTableNumber u8 | n | n × UpmixItemId``
     - ``mi0/v0``
   * - 0D
     - ``E1 | 0D | n | n × UpmixItemId``
     - ``mi0/p0``

The AudioExclusiveFunctionType lists name the functions that cannot run at the same time as this
one (``DeviceCapabilityTableset2Builder.s``).

**AUDIO_RET_STATUS (``E3``) / AUDIO_NTFY_STATUS (``E5``)** (``qm0/m0``, ``qm0/j`` dispatch):

.. list-table::
   :header-rows: 1

   * - Type
     - Layout
     - Class
   * - 00
     - ``E3 | 00 | EnableDisable``
     - ``qm0/p0``, ``qm0/m``
   * - 01, 0D
     - ``E3 | type | EnableDisable``
     - ``mi0/l1``, ``f0``; ``mi0/t0``, ``j0``
   * - 02, 05
     - ``E3 | type | EnableDisable enabled | EnableDisable (unnamed)``
     - ``rm0/a``; ``qm0/r0``, ``o``, ``q0``, ``n``
   * - 03, 04, 06, 07
     - ``E3 | type | EnableDisable``
     - ``qm0/o0``, ``qm0/l``
   * - 08
     - ``E3 | 08 | EnableDisable | OnOffSettingValue isAssigned``
     - ``qm0/s0``, ``qm0/p``; ``listeningoptionassigncustomizable.a``
   * - 09, 0B
     - ``E3 | type | EnableDisable | n | n × StatusErrorCodeType`` (disable reasons)
     - ``qm0/n0``, ``k``; ``mi0/k1``, ``e0``
   * - 0A
     - ``E3 | 0A | EnableDisable | PreferredSoundEffect``
     - ``qm0/t0``, ``qm0/q``; ``w40/b``
   * - 0C
     - ``E3 | 0C | EnableDisable | optimizeStatus u8``
     - ``mi0/z0``, ``mi0/n0``

**AUDIO_SET_STATUS (``E4``)**: only ``E4 | 0C | hrtfId u8 (0–127)`` (``mi0/r1``), sent by
``V2Audio360UpmixOptimizationRepository.setOptimizeStatus`` from the 360 Reality Audio
sound-comparison setup (``immersiveaudio/setupsoundcomparison/view/f``).
``Audio360UpmixOptimizationUseCase.b`` maps the comparison ID to ``hrtfId`` 0–32 with a fixed table
("7"→0, "134"→1, "154"→2, "42"→3, "133"→4, "56"→5, "69"→6, "72"→7, "87"→8, "99"→9, "94"→10,
"105"→11, "109"→12, "120"→13, "15"→14, "140"→15, "16"→16, "202"→17, "195"→18, "206"→19, "210"→20,
"211"→21, "213"→22, "228"→23, "234"→24, "246"→25, "247"→26, "252"→27, "260"→28, "264"→29, "58"→30,
"272"→31, "299"→32) and skips IDs not in the table; it sends only while ``optimizeStatus >= 0``
(``Audio360UpmixOptimizationUseCase.e``).

Type ``0C`` status ``optimizeStatus`` is a signed byte ``-1..127`` (``mi0/z0``): the HRTF number in
use, ``FF`` (-1) = none (``ye0/b.h()`` ``isOptimized = optimizeStatus >= 0``; shown as "current
HRTF No" by ``DebugUpmixHrtfNoConversionViewModel``). Capability ``upmixTableNumber`` (u8,
``mi0/v0``) is stored in ``ye0/b`` and read only by ``toString``/``dump``.

**AUDIO_RET_PARAM (``E7``) / AUDIO_SET_PARAM (``E8``) / AUDIO_NTFY_PARAM (``E9``)** (``qm0/d0``,
``u0``, ``r``):

.. list-table::
   :header-rows: 1

   * - Type
     - RET / NTFY layout
     - SET layout
     - Classes (RET, NTFY, SET)
   * - 00, 02
     - ``| type | PriorMode``
     - same
     - ``qm0/f0``, ``s``, ``w0``; ``g0``, ``u``, ``y0``
   * - 01, 0B
     - ``| type | UpscalingTypeAutoOff``
     - same
     - ``mi0/h1``, ``b0``, ``v1``; ``g1``, ``a0``, ``u1``
   * - 03, 09
     - ``| type | OnOffSettingValue | RoomSize``
     - same
     - ``qm0/e0``, ``d``, ``v0``
   * - 04
     - ``| 04 | OnOffSettingValue``
     - same
     - ``qm0/j0``, ``g``, ``b1``
   * - 05
     - RET ``| 05 | PriorMode``; NTFY ``| 05 | PriorMode | SwitchingStream``
     - ``| 05 | PriorMode | EnableDisable``
     - ``qm0/f0``, ``t``, ``x0``
   * - 06
     - ``| 06 | OnOffSettingValue``
     - same
     - ``qm0/l0``, ``i``, ``d1``
   * - 07
     - ``| 07 | OnOffSettingValue``
     - same
     - ``qm0/i0``, ``f``, ``a1``
   * - 08
     - ``| 08 | n | n × ListeningOptionAssignCustomizableItem``
     - same
     - ``qm0/h0``, ``e``, ``z0``
   * - 0A
     - ``| 0A | UpmixItemId``
     - same
     - ``qm0/k0``, ``h``, ``c1``
   * - 0C, 0D
     - ``| type | n | n × (UpmixItemId | OnOffSettingValue)``
     - ``| type | UpmixItemId | OnOffSettingValue`` (one entry)
     - ``mi0/x0``, ``l0``, ``p1``; ``r0``, ``h0``, ``n1``; entry ``z1``/``x1``

The ``05`` SET's EnableDisable has no name (``qm0/x0.b.h(PriorMode, boolean)``, ``r00/c.b``) and is
always sent as ENABLE (``connectionmode.h.j`` → ``t00/e.b(…, true)``). For ``02``/``05`` status,
byte 2 is "enabled" (``rm0/a.b``) and byte 3 (``rm0/a.a``) is stored by ``t00/h`` / ``t00/c``
(``r00.g.c()``, ``r00.a.d()``) but read by no UI code (``connectionmode/r``,
``ConnectionModeClassicLeShortcutView``, ``ConnectionModeClassicLEASettingThirdLayerFragment`` read
only byte 2 and the PriorMode).

The app never sends ``E0 00`` or ``E0 02`` (``hv/e`` requests AUDIO capabilities for ``03``-``0A``,
KMP ``ve0/d`` for ``01``, ``0B``-``0D``) and ``qm0/v`` has no parser for them: ``00``/``02`` are
enabled by FunctionType ``E1``/``E3`` alone.

Validator quirk (``qm0/n0``, ``qm0/k``): for type ``09`` they check ``length >= count + 3`` while
the list starts at byte 4, so a list one byte short is accepted and truncated. The ``05`` NTFY's
``SwitchingStream`` tells the app which stream the device is switching to (``t00/c``).

.. _playback-and-audio-enums-1:

Enums
~~~~~

.. list-table::
   :header-rows: 1

   * - Enum
     - Values
     - Class
   * - v1 ConnectionModeSettingType
     - ``00`` SOUND_CONNECTION
     -
   * - v1 ConnectionModeSettingValue
     - ``00`` SOUND_QUALITY_PRIOR, ``01`` CONNECTION_QUALITY_PRIOR
     -
   * - v2 PriorMode
     - ``00`` SOUND_QUALITY_PRIOR, ``01`` CONNECTION_QUALITY_PRIOR, ``02`` LOW_LATENCY_PRIOR_BETA
       (LE Audio only, ``QualityPriorValue``)
     -
   * - UpscalingType
     - ``00`` DSEE_HX, ``01`` DSEE, ``02`` DSEE_HX_AI, ``03`` DSEE_ULTIMATE (v2 only)
     - v1 ``UpscalingType``, KMP ``ProtocolUpscalingType``
   * - v1 UpscalingSettingType
     - ``00`` AUTO_OFF
     -
   * - UpscalingSettingValue / UpscalingTypeAutoOff
     - ``00`` OFF, ``01`` AUTO (not inverted, v1 and v2)
     -
   * - RoomSize (BGM)
     - ``00`` SMALL, ``01`` MIDDLE, ``02`` LARGE
     -
   * - UpmixItemId
     - ``00`` NONE, ``01`` CINEMA, ``02`` GAME, ``03`` MUSIC
     -
   * - PreferredSoundEffect
     - ``00`` MDR_UPMIX, ``01`` BRAVIA_3D_SURROUND
     -
   * - SwitchingStream
     - ``00`` NONE, ``01`` LE_AUDIO, ``02`` CLASSIC_AUDIO
     -
   * - LDACExclusiveFeature
     - ``00`` GATT_CONNECTABLE
     -
   * - ListeningOptionAssignCustomizableItem
     - ``00`` STANDARD, ``01`` BGM, ``02`` UPMIX_CINEMA, ``03`` UPMIX_GAME, ``04`` UPMIX_MUSIC
     -
   * - ListeningOptionAssignFlexibility
     - ``00`` FIXED, ``01`` FLEXIBLE
     -
   * - ListeningOptionAssignIsMandatory
     - ``00`` MANDATORY, ``01`` NOT_MANDATORY
     -
   * - StatusErrorCodeType
     - ``00`` CALLING, ``01`` DEMO_MODE, ``02`` LE_AUDIO_CONNECTED, ``03`` LE_AUDION_MUSIC_PLAYING
       (sic), ``04`` TANDEM_OVER_GATT_CONNECTED, ``05`` VOICE_UI_GOOGLE, ``06`` VOICE_UI_SONY,
       ``07`` VOICE_UI_TENCENT, ``08`` UPMIX_CINEMA, ``09`` UPMIX_GAME, ``0A`` UPMIX_MUSIC, ``0B``
       LISTENING_MODE_IS_NOT_STANDARD (``BSON.REGEX``), ``FE`` OTHER
     -
   * - AudioExclusiveFunctionType
     - ``00`` EQUALIZER, ``01`` DSEE, ``02`` HEAD_TRACKER, ``03`` LE_AUDIO, ``04`` IMMERSIVE_AUDIO,
       ``05`` SAR_OPTIMIZATION, ``06`` GOOGLE_ASSISTANT, ``07`` SPATIAL_AUDIO, ``08`` BGM_MODE,
       ``09`` UPMIX_CINEMA, ``0A`` SONY_VOICE_ASSISTANT, ``0B`` TENCENT_XIAOWEI, ``0C``
       VOICE_CONTENTS, ``0D`` SOUND_LEAKAGE_REDUCTION, ``0E`` BRAVIA_3D_SURROUND, ``0F``
       UPMIX_SERIES
     -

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
     - Class
   * - v1
     - COMMON_GET_AUDIO_CODEC
     - ``18 | 00``
     - ``em0/c``
   * - v1
     - COMMON_RET_AUDIO_CODEC / COMMON_NTFY_AUDIO_CODEC
     - ``19/1B | 00 | AudioCodec``
     - ``em0/q1``, ``em0/p0``
   * - v1
     - COMMON_GET_UPSCALING_EFFECT
     - ``14 | 00``
     - ``em0/k0``
   * - v1
     - COMMON_RET_UPSCALING_EFFECT / COMMON_NTFY_UPSCALING_EFFECT
     - ``15/17 | 00 | UpscalingEffectType | UpscalingEffectStatus``
     - ``em0/y2``, ``em0/l1``
   * - v2
     - COMMON_GET_STATUS (codec)
     - ``12 | 02``
     -
   * - v2
     - COMMON_RET_STATUS / COMMON_NTFY_STATUS (codec)
     - ``13/15 | 02 | AudioCodec``
     - ``sm0/o``, ``sm0/e``
   * - v2
     - COMMON_GET_STATUS (upscaling)
     - ``12 | 03``
     -
   * - v2
     - COMMON_RET_STATUS / COMMON_NTFY_STATUS (upscaling)
     - ``13/15 | 03 | UpscalingEffectType | UpscalingEffectStatus``
     - ``sm0/s``, ``sm0/h``

``00`` is v1 ``CommonCapabilityInquiredType.FIXED_VALUE``; ``02``/``03`` are v2
``CommonInquiredType`` AUDIO_CODEC / UPSCALING_EFFECT.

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

   * - v1 (``OptimizerInquiredType``)
     - v2 (``OptInquiredType``)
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
     - Class
   * - OPT_GET_CAPABILITY
     - ``80 | 01``
     - ``em0/s``, ``ei0/b``
   * - OPT_RET_CAPABILITY
     - ``81 | 01 | optimizationTimeSec u8 | PersonalMeasureType | personalMeasureTimeSec u8 | BarometricMeasureType | barometricMeasureTimeSec u8``
     - ``em0/g2``, ``ei0/l``
   * - OPT_GET_STATUS
     - ``82 | 01``
     - ``em0/u``, ``ei0/f``
   * - OPT_RET_STATUS / OPT_NTFY_STATUS
     - ``83/85 | 01 | CommonStatus | OptimizerStatus``
     - ``em0/i2``, ``b1``; ``ei0/p``, ``j``
   * - OPT_SET_STATUS
     - ``84 | 01 | CommonStatus | OptimizerControl``
     - ``em0/j3``, ``ei0/r``
   * - OPT_GET_PARAM
     - ``86 | 01``
     - ``em0/t``, ``ei0/d``
   * - OPT_RET_PARAM / OPT_NTFY_PARAM
     - ``87/89 | 01 | PersonalMeasureType | personalValue | BarometricMeasureType | barometricValue``
     - ``em0/h2``, ``a1``; ``ei0/n``, ``h``

``personalValue`` / ``barometricValue`` are read as plain u8 (``em0/h2``); their v1 enums are
``PersonalValue`` and ``BarometricPressureValue`` (below).

.. _playback-and-audio-v2-messages-2:

v2 messages
~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Message
     - Types
     - Layout
     - Class
   * - OPT_GET_CAPABILITY
     - all
     - ``80 | type``
     - ``gn0/a``; ``si0/e``, ``f``, ``b``
   * - OPT_RET_CAPABILITY
     - 00
     - ``81 | 00 | optimizationTimeSec | personalMeasureTimeSec | barometricMeasureTimeSec`` (u8,
       each ≠ 0)
     - ``gn0/o``, ``si0/q0``; ``hv/a.B``
   * -
     - 01
     - ``81 | 01 | optimizationTimeSec | personalMeasureTimeSec``
     - ``gn0/n``, ``si0/r0``
   * -
     - 02
     - ``81 | 02 | optimizationTimeSec | barometricMeasureTimeSec``
     - ``gn0/m``, ``si0/n0``
   * -
     - 31
     - ``81 | 31 | n | n × OptExclusiveFunctionType``
     - ``gn0/p``
   * - OPT_GET_STATUS
     - all
     - ``82 | type``
     - ``gn0/c``; ``si0/s``, ``t``, ``p``, ``v``
   * - OPT_RET_STATUS / OPT_NTFY_STATUS
     - 00 01 02
     - ``83/85 | type | EnableDisable | OptimizerStatus``
     - ``gn0/v``, ``i``; ``si0/e1``, ``f1``, ``b1``, ``i0``, ``j0``, ``f0``
   * -
     - 30
     - ``83/85 | 30 | EnableDisable | OptExclusiveFunctionType`` ("description")
     - ``si0/h1``, ``l0``
   * -
     - 31
     - ``83/85 | 31 | EnableDisable | AdjustSynchronizationStatus``
     - ``gn0/x``, ``k``
   * - OPT_SET_STATUS
     - 00 01 02
     - ``84 | type | 00 (ENABLE) | OptimizerControl``
     - ``gn0/a0`` (requires ENABLE); ``si0/o1``, ``p1``, ``l1``
   * - OPT_GET_PARAM
     - all
     - ``86 | type``
     - ``gn0/b``; ``si0/k``, ``l``, ``h``, ``n``
   * - OPT_RET_PARAM / OPT_NTFY_PARAM
     - 00
     - ``87/89 | 00 | PersonalValue | BarometricPressure``
     - ``gn0/t``, ``g``; ``si0/w0``, ``a0``
   * -
     - 01
     - ``87/89 | 01 | PersonalValue``
     - ``gn0/s``, ``f``; ``si0/x0``, ``b0``
   * -
     - 02
     - ``87/89 | 02 | BarometricPressure``
     - ``gn0/r``, ``e``; ``si0/t0``, ``x``
   * -
     - 30
     - ``87/89 | 30 | OnOffSettingValue``
     - ``si0/z0``, ``d0``
   * -
     - 31
     - ``87/89 | 31 | OnOffSettingValue | AdjustSynchronizationValue``
     - ``gn0/u``, ``h``
   * - OPT_SET_PARAM
     - 30
     - ``88 | 30 | OnOffSettingValue``
     - ``si0/j1``
   * -
     - 31
     - ``88 | 31 | OnOffSettingValue | AdjustSynchronizationValue``
     - ``gn0/z``

NC optimizer flow (``kmp/.../model/opt/ncoptimizer/i`` reducer,
``feature/ncoptimizer/NcOptimizationViewModel``):

1. On opening the screen, with the function enabled and status IDLE or OPTIMIZER_END, the app sends
   ``84 | type | 00 | 01`` START (``V2NcOptimizerRepository.y``). A stale OPTIMIZER_END is ignored
   until IDLE or a progress status arrives.

2. NTFY_STATUS ``01`` IN_PROGRESS_OF_PERSONAL, ``02`` IN_PROGRESS_OF_BAROMETRIC_PRESSURE (treated
   as OPTIMIZING when barometric is unsupported, ``i.d``), ``10`` OPTIMIZING drive the screens.

3. ``11`` OPTIMIZER_END → completed; IDLE while running ends the screen (``i.e``). The measured
   values come from the param (PersonalValue MEASURED, BarometricPressure in atm).

4. Back/cancel before completion sends ``84 | type | 00 | 00`` CANCEL once
   (``NcOptimizationViewModel.U``, ``V`` → ``Y``).

Capability times are progress-animation durations, ``seconds × 1000`` ms per phase:
``personalMeasureTimeSec``, ``barometricMeasureTimeSec``, ``optimizationTimeSec`` (``a0()``); the
app has no timeout.

Type ``30`` (sound field optimization) has no capability request:
``V2SoundFieldOptimizationRepository`` only fetches status and param, and ``hv/e`` sends
OPT_GET_CAPABILITY only for ``00``-``02`` and ``31``. Type ``31`` (TV sound booster):
AdjustSynchronizationStatus ENABLE allows changing the delay ("Adjust synchronization with TV
audio", ``TVSB_Setting_Delay_Title``, 0–50 ms); the delay row is enabled only when the function is
enabled, the booster is ON and this status is ENABLE (``ip/j.Nd``, model ``q40/b``). There is no
SET_STATUS for ``31`` (``gn0/a0`` covers ``00``-``02``).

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
       ``10`` OPTIMIZING, ``11`` OPTIMIZER_END (``BSON.NUMBER_INT``/``TIMESTAMP``)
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

Inquired types (``VptInquiredType``): ``00`` NO_USE, ``01`` VPT, ``02`` SOUND_POSITION. Features
``j40`` (VPT presets) and ``s50`` (sound position).

.. list-table::
   :header-rows: 1

   * - Message
     - Type
     - Layout
     - Class
   * - VPT_GET_CAPABILITY
     - 01 02
     - ``40 | type | DisplayLanguage`` (3 bytes)
     - ``em0/l0``
   * - VPT_RET_CAPABILITY
     - 01
     - ``41 | 01 | n | n × (VptPresetId | len u8 | UTF-8[len])`` (preset names)
     - ``em0/z2.c``, entry ``gm0/d1``
   * -
     - 02
     - ``41 | 02 | SoundPositionType``
     - ``em0/z2.b``
   * - VPT_GET_STATUS
     - 01 02
     - ``42 | type``
     - ``em0/n0``
   * - VPT_RET_STATUS / VPT_NTFY_STATUS
     - 01 02
     - ``43/45 | type | CommonStatus``
     - ``em0/b3``, ``em0/n1`` (NTFY: out-of-range read as ENABLE)
   * - VPT_GET_PARAM
     - 01 02
     - ``46 | type``
     - ``em0/m0``
   * - VPT_RET_PARAM / VPT_SET_PARAM / VPT_NTFY_PARAM
     - 01
     - ``47/48/49 | 01 | VptPresetId``
     - ``em0/a3``, ``t3``, ``m1`` + ``gm0/b1``
   * -
     - 02
     - ``47/48/49 | 02 | SoundPositionPresetId``
     - same + ``gm0/i0``

Preset name length > 128 is treated as 0 (``em0/z2.c``). ``DisplayLanguage`` is the ``MdrLanguage``
table in :doc:`voice-guidance.md <voice-guidance>` (language for the preset names).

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
       REAR_RIGHT (``BSON.TIMESTAMP``/``NUMBER_LONG``)

.. _playback-and-audio-sports-v1-only-training-mode:

SPORTS (v1 only): training mode
-------------------------------

Inquired types (``SportsInquiredType``): ``00`` NO_USE, ``01`` TRAINING_MODE. Feature: Quick Sound
/ training mode (``o40/d``, sender ``p40/d``, reader ``z50/r0``). From the payloads, training mode
holds its own NC/ASM and EQ settings, separate from the normal ones.

.. list-table::
   :header-rows: 1

   * - Message
     - Layout
     - Class
   * - SPORTS_GET_CAPABILITY
     - ``B0 | 01``
     - ``em0/a0``
   * - SPORTS_RET_CAPABILITY
     - ``B1 | 01 | CommonOnOffSettingType (00) | TrainingModeAvailableEffectType``
     - ``em0/o2``, ``gm0/l0``; ``fv/a.p``
   * - SPORTS_GET_STATUS
     - ``B2 | 01``
     - ``em0/d0``
   * - SPORTS_RET_STATUS / SPORTS_NTFY_STATUS
     - ``B3/B5 | 01 | CommonStatus``
     - ``em0/r2``, ``g1``, ``gm0/r0``
   * - SPORTS_GET_PARAM
     - ``B6 | 01``
     - ``em0/c0``
   * - SPORTS_RET_PARAM / SPORTS_SET_PARAM / SPORTS_NTFY_PARAM
     - ``B7/B8/B9 | 01 | 00 (ON_OFF) | CommonOnOffSettingValue (00 OFF, 01 ON)``
     - ``em0/q2``, ``p3``, ``f1``, ``gm0/q0``
   * - SPORTS_GET_EXTENDED_PARAM
     - ``BA | 01 | TrainingModeExParameterType``
     - ``em0/b0``
   * - SPORTS_RET/SET/NTFY_EXTENDED_PARAM
     - ``BB/BC/BD | 01 | TrainingModeExParameterType | data``
     - ``em0/p2``, ``o3``, ``e1``, ``gm0/p0``

Extended-parameter ``data`` (``gm0/p0``):

.. list-table::
   :header-rows: 1

   * - ExParameterType
     - data
     - Class
   * - ``01`` RESET_SETTINGS
     - none
     - ``gm0/p0.g``
   * - ``10`` NCASM_SETTINGS, ``11`` NCASM_ACTUAL_EFFECTS
     - ``NcAsmEffect | NcAsmSettingType | ncValue u8 | AsmSettingType | AsmId | asmLevel u8``
     - ``gm0/o0``
   * - ``12`` ASM_SETTINGS, ``13`` ASM_ACTUAL_EFFECTS
     - ``NcAsmEffect | AsmSettingType | AsmId | asmLevel u8``
     - ``gm0/m0``
   * - ``20`` PRESET_EQ_SETTINGS, ``21`` PRESET_EQ_ACTUAL_EFFECTS
     - ``EqPresetId | n | n × level`` (app writes n = 0)
     - ``gm0/n0``

.. list-table::
   :header-rows: 1

   * - Enum
     - Values
   * - TrainingModeAvailableEffectType
     - ``00`` NO_USE, ``01`` TYPE1 (NC/ASM + EQ, ``o40/f``), ``02`` TYPE2 (ASM-only + EQ,
       ``o40/g``)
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
     - ``00`` OFF … see the EQ documentation (``v1/table1/param/EqPresetId``)

Training-mode levels use the main EQ encoding, unsigned ``0 .. steps-1`` with the main EQ's steps
and band info: ``quicksound/r`` shows Clear Bass as ``level - (steps - 1) / 2`` with ``steps`` from
the main EQ feature. The app sends only the preset, ``n = 0`` (``p40/d.d``, ``quicksound/r``).

``em0/u2`` (SYSTEM_RET_EXTENDED_PARAM, smart talking mode) builds itself with the
``SPORTS_RET_EXTENDED_PARAM`` opcode (``0xBB``) although ``Command.java`` registers it for
``0xFB``; it is only parsed, never sent, so the wrong opcode has no effect on the wire.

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
