.. _voice-guidance-voice-guidance-toggle-language-volume:

Voice guidance: toggle, language, volume
========================================

Unverified against hardware; read from Sound Connect 13.4.0.

Voice guidance has its own group in **command table 2** (``DATA_MDR_NO2``, ``0x0E``).

.. _voice-guidance-opcodes-table-2:

Opcodes (table 2)
-----------------

.. list-table::
   :header-rows: 1

   * - Opcode
     - Name
     - Opcode
     - Name
   * - ``0x40``
     - GET_CAPABILITY
     - ``0x41``
     - RET_CAPABILITY
   * - ``0x42``
     - GET_STATUS
     - ``0x43``
     - RET_STATUS
   * - ``0x44``
     - SET_STATUS
     - ``0x45``
     - NTFY_STATUS
   * - ``0x46``
     - GET_PARAM
     - ``0x47``
     - RET_PARAM
   * - ``0x48``
     - **SET_PARAM**
     - ``0x49``
     - NTFY_PARAM
   * - ``0x4A``
     - GET_EXTENDED_PARAM
     - ``0x4B``
     - RET_EXTENDED_PARAM

``0x4A``/``0x4B`` exist only in v2 (v1 table 2 stops at ``0x49``; ``reference/commands.json``).

.. _voice-guidance-inquired-types:

Inquired types
--------------

v2. The headphones announce which ones they have through the table-2 support-function list
(``CONNECT_GET_SUPPORT_FUNCTION``):

.. list-table::
   :header-rows: 1

   * - Type
     - Meaning
     - Function byte
   * - ``00``
     - settings; voice data by MTK transfer, language switch **not** supported
     - ``40``
   * - ``01``
     - settings; voice data by MTK transfer, language switch supported
     - ``41``, ``42`` (``42`` = also volume)
   * - ``02``
     - settings with language switch (``SUPPORT_LANGUAGE_SWITCH``)
     - ``44``
   * - ``03``
     - on/off only (``ONLY_ON_OFF_SETTING``)
     - ``45``
   * - ``20``
     - guidance volume
     - (with ``42``)
   * - ``21``
     - guidance volume, fixed to 5 steps
     - ``43``
   * - ``30``
     - battery-level voice
     - ``46``
   * - ``31``
     - power on/off sound
     - ``47``
   * - ``32``
     - ULT button beep on/off
     - ``48``

v1: ``01`` ``VOICE_GUIDANCE_SETTING`` only.

.. _voice-guidance-encodings:

Encodings
---------

- **OnOff** (``OnOffSettingValue``): ``00`` on, ``01`` off. **EnableDisable**: ``00`` enable,
  ``01`` disable.

- **StatusType** (v2): ``00`` on/off, ``01`` language.

- **SupportsSwitch**: ``00`` not supported, ``01`` supported. The app reads it as "supports on/off
  switch".

- **Volume**: signed byte, ``-2``..``+2`` (``FE FF 00 01 02``) for both ``20`` and ``21``. The app
  shows it as ``%+d``.

- **Strings** (in ``4B``): length byte then UTF-8; the app caps reads at 128.

**Language**:

.. list-table::
   :header-rows: 1

   * - Byte
     - Language
     - Byte
     - Language
   * - ``00``
     - undefined
     - ``09``
     - Finnish
   * - ``01``
     - English
     - ``0A``
     - Russian
   * - ``02``
     - French
     - ``0B``
     - Japanese
   * - ``03``
     - German
     - ``0C``
     - Simplified Chinese ¹
   * - ``04``
     - Spanish
     - ``0D``
     - Brazilian Portuguese
   * - ``05``
     - Italian
     - ``0E``
     - Traditional Chinese ¹
   * - ``06``
     - Portuguese
     - ``0F``
     - Korean
   * - ``07``
     - Dutch
     - ``10``
     - Turkish
   * - ``08``
     - Swedish
     - ``F0``
     - Chinese

¹ The voice guidance messages validate against a language set that has no ``0C``/``0E``, so those
two bytes make a voice guidance payload invalid to the app.

.. _voice-guidance-messages-v2:

Messages (v2)
-------------

All byte counts include the opcode.

.. list-table::
   :header-rows: 1

   * - Message
     - Types
     - Bytes
   * - Get capability
     - ``00`` ``01`` ``02``
     - ``40`` | type
   * - Capability reply
     - ``00``
     - ``41`` | ``00`` | numOfFeature (``04``) | Resumable | TWS | BgTransfer | SupportsSwitch (7
       bytes)
   * - Capability reply
     - ``01``
     - ``41`` | ``01`` | numOfFeature (``04``) | Resumable | TWS | BgTransfer | SupportsSwitch | n
       | n × language
   * - Capability reply
     - ``02``
     - ``41`` | ``02`` | SupportsSwitch | n | n × language
   * - Get status
     - ``00`` ``01`` ``02``
     - ``42`` | type | StatusType
   * - Get status
     - ``03`` ``21`` ``30`` ``31`` ``32``
     - ``42`` | type
   * - Status reply / notify
     - ``00`` ``01`` ``02``
     - ``43``/``45`` | type | StatusType | EnableDisable
   * - Status reply / notify
     - ``03`` ``21`` ``30`` ``31`` ``32``
     - ``43``/``45`` | type | EnableDisable
   * - Set status
     - ``00`` ``01``
     - ``44`` | type | StatusType | EnableDisable
   * - Get param
     - any
     - ``46`` | type
   * - Param reply
     - ``00`` ``03`` ``30`` ``31`` ``32``
     - ``47`` | type | OnOff
   * - Param reply
     - ``01`` ``02``
     - ``47`` | type | OnOff | language
   * - Param reply
     - ``20`` ``21``
     - ``47`` | type | volume
   * - Set param
     - ``00`` ``01`` ``03`` ``30`` ``31`` ``32``
     - ``48`` | type | OnOff
   * - Set param
     - ``02``
     - ``48`` | ``02`` | OnOff | language
   * - Set param
     - ``20`` ``21``
     - ``48`` | type | volume | feedback-sound OnOff
   * - Notify param
     - ``00`` ``01`` ``03`` ``30`` ``31`` ``32``
     - ``49`` | type | OnOff
   * - Notify param
     - ``02``
     - ``49`` | ``02`` | OnOff | language
   * - Notify param
     - ``20`` ``21``
     - ``49`` | type | volume
   * - Get extended param
     - ``01``
     - ``4A`` | ``01``
   * - Extended param reply
     - ``01``
     - see below

Notes:

- The app sends GET_CAPABILITY only for ``00``, ``01``, ``02``, and rejects other types in the
  reply.

- Type ``20`` has no STATUS messages; ``21`` does.

- Capability reply, types ``00``/``01``: bytes 3, 4, 5 are ``EnableDisable`` flags (*Resumable*,
  *TWS*, *Background Transfer*, ``ENABLE`` = true). Byte 2 is **numOfFeature**, the count of the
  flag bytes that follow (Resumable, TWS, BgTransfer, SupportsSwitch = ``04``). The firmware-update
  capabilities carry the same flag block (see
  :ref:`firmware-update.md <firmware-update-capability>`). The voice guidance app never reads it;
  the length need only be ≥ byte 2 + 3, and type ``00`` must be exactly 7 bytes, so the
  value is at most ``04``. ``n`` is a count.

- In the language-capable types, OnOff is guidance on/off. In types ``30``/``31``/``32`` it is that
  feature's on/off.

- Volume set, 4th byte: the feedback-sound flag, OnOff (``00`` = play). It asks the headphones to
  play the guidance at the new level. The **Play Test Audio** button sends only this:
  ``48 | type | current volume | 00`` (UI part ``VOICE_GUIDANCE_SETTING_TEST_VOICE``). Slider moves
  send ``00``, or ``01`` while TalkBack touch exploration is on, because then every step is sent.

- **Types ``20`` and ``21``** carry the same volume (−2..+2) and the app draws the same 5-step
  slider for both. The difference is in where they come from:

.. list-table::
   :header-rows: 1

   * -
     - ``20`` VOLUME
     - ``21`` VOLUME_SETTING_FIXED_TO_5_STEPS
   * - Function byte
     - ``42`` (part of the language/settings screen)
     - ``43`` (its own list item ``VOICE_GUIDANCE_VOLUME_SETTING_MTK_FIXED_TO_5_STEPS``)
   * - Read on connect
     - ``46 | 20`` only
     - ``42 | 21`` (status) and ``46 | 21``
   * - STATUS
     - none
     - ``43``/``45 | 21 | EnableDisable``: whether the slider is enabled

Neither type has a capability message carrying a range; "fixed to 5 steps" is the −2..+2 range
above.

.. _voice-guidance-extended-param-reply-4b-type-01:

Extended param reply (``4B``, type ``01``)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

::

   4B | 01 | required time (1, 01–80, minutes)
      | n1 (1, ≥01) | category ID (n1) | n2 (1, ≥01) | serial number (n2)
      | battery threshold (1, 00–64) | battery threshold for interrupt (1, 00–64)
      | n3 (1, ≥01) | unique ID (n3)
      | count (1, ≥01) | count × { language (1) | n (1, ≥01) | service ID (n) }

Required time is shown to the user as "The transfer may take around %d minutes …", so it is in
**minutes**.

.. _voice-guidance-changing-the-language:

Changing the language
---------------------

**Type ``02``**: one message, ``48 | 02 | OnOff | language``. The device confirms with
``49 | 02 | OnOff | language``.

**Type ``01``**: the language is changed by **downloading a voice data package from Sony's update
server and writing it to the headphones as an MTK (Airoha) FOTA**. The app sequence:

1. On connect: ``40 | 01`` → ``41`` (language list); ``4A | 01`` → ``4B``. Then ``42 | 01 | 00``
   (on/off status; only if SupportsSwitch), ``42 | 01 | 01`` (language status), ``46 | 01`` →
   current OnOff and language. Function byte ``42`` additionally reads ``46 | 20`` (volume).

2. The user picks a language. The app looks up that language's **service ID** from the ``4B`` list
   and starts the update with the category ID and serial number from ``4B``.

3. Metadata: ``https://info.update.sony.net/{categoryId}/{serviceId}/info/info.xml``. The file has
   a header with digest (``HAS0001``–``0003``: none/MD5/SHA-1) and encryption (``ENC0001``–``0003``:
   none/3DES/AES) IDs. Its ``ApplyConditions`` rules use keys such as ``Model``, ``FirmwareVersion``
   and ``SerialNo`` and point to ``Distributions`` (``URI``, ``Size``). The app passes model name,
   firmware version and the ``4B`` serial number.

4. The package is downloaded.

5. Before the transfer: ``44 | 01 | 01 | 00`` (language status → ENABLE, "update mode"), and the
   app waits for ``45 | 01 | 01 | 00``. The same message with ``01`` (DISABLE) is sent on the
   finish/abort paths.

6. **The transfer does not use the MDR protocol.** The binary is handed to the Airoha RACE OTA
   library, which opens its own link: SPP UUID ``8901DFA8-5C7E-4D8F-9F0C-C2B70683F5F0``, or GATT
   service ``DC405470-A351-4A59-97D8-2E2E3B207FBB`` (TX ``BFD869FA-…``, RX ``2A6B6575-…``). Then it
   runs the install step. The RACE packet format, IDs and FOTA sequence are in
   :ref:`ble-and-other-transports.md, Airoha RACE <ble-and-other-transports-airoha-race>`.

7. The headphones reconnect. The app re-runs its initial sequence and compares the current language
   with the one it expected.

The table-1 UPDT group is not used anywhere in this path.

**Type ``00``**: the app reads on/off status, language status and OnOff. It sends no extended-param
request and never gets a language list, category ID or service ID, so the app cannot change the
language.

.. _voice-guidance-v1-settings:

v1 (``VOICE_GUIDANCE_SETTING``)
-------------------------------

Table 2, same opcodes ``40``–``49``. Inquired type ``01`` only. Sub-type enums:

.. list-table::
   :header-rows: 1

   * - Enum
     - Values
   * - StatusType
     - ``01`` ON_OFF, ``02`` LANGUAGE
   * - DetailedDataType
     - ``01`` ON_OFF, ``02`` LANGUAGE, ``03`` REQUIRED_TIME, ``04`` DOWNLOAD_SERVER_METHOD, ``05``
       UPDATE_METHOD
   * - VoiceGuidanceSettingValue
     - ``00`` OFF, ``01`` ON (**not** inverted)
   * - SupportsSwitch
     - ``00`` not supported, ``01`` supported
   * - DownloadServerMethod
     - ``01`` AUTOMAGIC (the only accepted value)
   * - CommonStatus
     - ``00`` ENABLE, ``01`` DISABLE

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
   * - Get capability
     - ``40 | 01``
   * - Capability
     - ``41 | 01 | SupportsSwitch on/off | SupportsSwitch language`` (4 bytes), or
       ``… | n | n × language`` (n + 5 bytes) when language switch is supported
   * - Get status
     - ``42 | 01 | StatusType``
   * - Status reply / notify / set
     - ``43``/``45``/``44 | 01 | StatusType | CommonStatus`` (4 bytes)
   * - Get param
     - ``46 | 01 | DetailedDataType``
   * - Param reply, ON_OFF
     - ``47 | 01 | 01 | VoiceGuidanceSettingValue``
   * - Param reply, LANGUAGE
     - ``47 | 01 | 02 | language``
   * - Param reply, REQUIRED_TIME
     - ``47 | 01 | 03 | minutes`` (≥ 1; values above 128 are clamped to 128)
   * - Param reply, DOWNLOAD_SERVER_METHOD
     - ``47 | 01 | 04 | 01 | n1 | category ID | n2 | serial number | count | count × {language | n | service ID}``
       (all lengths ≥ 1)
   * - Param reply, UPDATE_METHOD (CSR ``1x``)
     - ``47 | 01 | 05 | UpdateMethod | TxPower (i8) | battery threshold (0–100)`` (6 bytes)
   * - Param reply, UPDATE_METHOD (MTK ``2x``)
     - ``47 | 01 | 05 | UpdateMethod | battery threshold (0–100) | threshold for interrupting (0–100) | n | unique ID for binding``
   * - Set / notify param
     - ``48``/``49 | 01 | 01 | VoiceGuidanceSettingValue`` (ON_OFF only)

- UpdateMethod is the shared enum from :doc:`firmware-update.md <firmware-update>` (high nibble
  ``10`` CSR, ``20`` MTK).

- Connect sequence: ``46 | 01 | 05``, plus the on/off, language, required-time and download-server
  GETs.

- On/off: ``48 | 01 | 01 | 01`` (on) / ``00`` (off). Update mode for a language change:
  ``44 | 01 | 02 | 00`` (ENABLE), answered by ``45 | 01 | 02 | CommonStatus``; ``01`` leaves it.

- The voice data is then written by the update library chosen by UpdateMethod: CSR GAIA
  (:ref:`ble-and-other-transports.md, CSR GAIA <ble-and-other-transports-csr-gaia>`) or Airoha RACE
  (as in v2).
