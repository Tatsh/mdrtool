.. _backup-restore-backuprestore-settings:

Backup/restore settings
=======================

Unverified against hardware; read from Sound Connect 13.4.0.

**There is no backup or restore command in the headphone protocol, and the app's backup does not
contain headphone settings.** The app's feature is called "Settings Take Over". It backs up and
syncs the **app's own settings and data** to Sony's cloud under the user's Sony account (production
host ``hc.sens.bda.ndmdhs.com``):

- **Backup**: the app builds the settings document from its local stores and uploads it, plus data
  files, to the cloud.

- **Restore / sync**: the app downloads it and writes each category back to the local store **only
  if that category's ``last_modified_time`` differs** from the local one, then writes the data
  files.

- Nothing in the backup feature sends a Tandem command. The only device data it reads is the
  **cached** support-function reply of each registered headphone (via the capability store). It
  uses that to decide whether Adaptive Sound Control data is worth backing up:

  - v1 (store key 0): function ``AUTO_NC_ASM``;

  - v2 (store key 1): ``AUTO_NCASM`` or ``ADAPTIVE_CONTROL_WITH_PARAMETER_NOTIFICATION``.

The native crypto library only supplies keys for the cloud account's tokens. It does not touch the
headphones. These are Sony's embedded secrets; they were deliberately not extracted, and a local
client does not need them.

.. _backup-restore-what-the-app-backs-up:

What the app backs up
---------------------

The settings document is JSON. Top level: ``sto_data_format_version`` (1), ``last_update_time``
(ms), and one object per category. Each category has ``format_version`` and ``last_modified_time``;
the other keys are listed below.

.. list-table::
   :header-rows: 1

   * - JSON key
     - Keys
   * - ``fw_update_settings_data``
     - ``fw_auto_update_on_off`` (bool), ``fw_auto_download_setting`` (tag)
   * - ``ia_setting_data``
     - timestamp only; the data are the files below (360 Reality Audio)
   * - ``asc_settings_data``
     - ``is_asc_enabled``, ``is_asc_opt_enabled``, ``is_place_learning_enabled``,
       ``is_activity_recognition_enabled``, ``is_notification_sound_enabled``;
       ``auto_nc_asm_persistent_data`` (one object per activity ``long_stay``, ``walk``, ``run``,
       ``vehicle``); ``asc_place_array`` (``palce_id`` [sic], ``place_type``, ``place_name``,
       ``latitude``, ``longitude``, ``geo_fence_radius_size``);
       ``asc_place_settings_persistent_array``
   * - ``asc_opt_settings_data``
     - ``asc_opt_enabled``
   * - ``yh_settings_data``
     - ``yh_record_enabled``, ``yh_visualize_enabled`` ("Your Headphones" listening history)
   * - ``sl_settings_data``
     - ``sl_setting`` (Safe Listening on/off), ``sl_sensitive_mode`` (WHO standard level name)
   * - ``svc_settings_data``
     - ``is_svc_mode`` (Safe Volume Control)
   * - ``sbl_settings_data``
     - ``sbl_settings``: a JSON string (default ``{}``), below

Each object under ``auto_nc_asm_persistent_data`` holds ``enabled``, ``ncAsmEffect``, ``ncAsmMode``,
``ncType``, ``ncValue``, ``asmType``, ``asmId``, ``asmValue``, ``asmRangeMin``, ``asmRangeMax``,
``asmRangeStep``, ``noiseAdaptiveOnOffValue`` and ``noiseAdaptiveSensitivity``. These are the
NC/ambient values that Adaptive Sound Control applies per activity (see
:doc:`adaptive-sound-control.md <adaptive-sound-control>`). They are the nearest thing to a
headphone setting in the backup, but they live in the app and go to the headphones only when ASC
switches.

**SBL** is **Scene-based Listening**. ``sbl_settings`` is one flat JSON object whose keys are the
Auto Play preferences on a whitelist (the scene settings under each scene's storage key), each
holding its boolean, int or string value, plus an environments string
(``{"OS": …, "AppVersion": …}``) and a further backup-data string. Restore is skipped when the
backup's ``AppVersion`` is newer than the running app.

Data files uploaded with the document (name, bytes and metadata):

.. list-table::
   :header-rows: 1

   * - File name
     - Content
     - Metadata (JSON)
   * - ``backupfile_brir*`` (all such files)
     - 360 Reality Audio personalisation (BRIR/HRTF) files as received from Sony's HRTF service;
       stored and uploaded byte for byte, never parsed
     - none
   * - ``backupfile_brir_h13``
     - older single BRIR blob, used when the list above is empty: the legacy HRTF file (Base64 MIME
       text), uploaded decoded
     - none
   * - ``yh_backup_file``
     - Your Headphones listening-record database file
     - ``format_version``, ``last_modified_time``, ``total_usage_time``, ``device_name_array``
       (``[{"device_name": …}]``)
   * - ``sl_realm_backup_file``
     - Safe Listening database file
     - ``format_version``, ``last_modified_time``
   * - ``yh_visualization_backup_file``
     - Your Headphones visualisation-filter database file
     - ``format_version``, ``last_modified_time``

The three database files are whole database files, in the engine selected per feature (default
Realm):

- **Realm**: the Realm file itself; ``format_version`` is the Realm schema version (for Safe
  Listening, ``VERSION_4`` → 4).

- **SQLite** (SQLDelight; ``your_headphones.db``, ``yh_visualize_filter.db``, and the Safe Listening
  database): the SQLite file. A restored Safe Listening file is accepted only if
  ``PRAGMA integrity_check`` returns ``ok`` and it has tables ``sl_device``, ``sl_log_data``,
  ``sl_current_data``, ``sl_connection_record``.

On restore, a Your Headphones file whose ``format_version`` equals the last Realm schema
(``VERSION_5`` / ``VERSION_3``) is treated as Realm and converted to SQLite; any other version is
restored as SQLite directly.

**The selection screen does not choose categories.** It offers two choices for when the phone and
the cloud both have newer data (the categories' ``last_modified_time`` values are compared):

- keep the phone's data (Backup);

- keep the cloud's data (Restore).

Everything above is always included.

.. _backup-restore-doing-it-locally:

Doing it locally
----------------

The app's backup is no help for the headphones' own settings. A local client can back those up
directly, with no cloud:

- **Backup**: for every feature the headphones report in their support-function list
  (``CONNECT_GET_SUPPORT_FUNCTION``, layouts in :doc:`models.md <models>`), send its GET command(s)
  and save the RET payloads (for example as JSON, keyed by command table, opcode and inquired
  type).

- **Restore**: for each saved setting, build the SET from that feature's document. Many SETs reuse
  the RET's fields (v2 speak to chat: ``F7 | type | OnOff | OnOff`` back as
  ``F8 | type | OnOff | OnOff``), but not all: v1 speak to chat replies with the mode only and sets
  one parameter per message (:doc:`speak-to-chat.md <speak-to-chat>`).

- Restore only to the **same model**, or check the capability replies first: inquired types and
  enum values differ between models and protocol versions.

.. _backup-restore-cloud-transport:

Cloud transport
---------------

All HTTPS, JSON bodies, 20 s timeout unless noted. Embedded client IDs and the native user
credential are not reproduced.

.. list-table::
   :header-rows: 1

   * - Constant
     - Value
   * - storage base
     - ``https://hc.sens.bda.ndmdhs.com/`` (QA ``https://qa-hc.sens.bdafrt.com/``)
   * - account (OAuth) base
     - ``https://v1.api.auth.seeds.services/`` (China ``https://v1.api-auth.seeds.sony.com.cn/``)
   * - anonymous-ID usage
     - ``HPC_Backup``
   * - settings ``data_usage`` / property key
     - ``Backup_Sensitive`` / ``Backup_Adaptive``
   * - file metadata key / item key
     - ``meta_data_key_value`` / ``internal_key``

**Headers**: every storage call sends ``x-api-version: v1``, ``Content-Type`` and
``Accept`` ``application/json``. File (``media_data``) and anonymous-ID calls add
``Authorization: Bearer <access token>``; settings (``data/property``) calls instead send
``x-anon-anoid`` and ``x-anon-anoid_token``.

**Sony account**: OAuth 2 authorization code with PKCE; ``POST {auth}token`` with
``grant_type=authorization_code&code=…&redirect_uri=…&client_id=…&code_verifier=…``, refreshed with
``grant_type=refresh_token`` (form-encoded); ``POST {auth}revoke`` on sign-out. The returned
``access_token`` is the Bearer token.

**Anonymous ID**:

.. list-table::
   :header-rows: 1

   * - Call
     - Request
     - Response
   * - create
     - ``POST {storage}anoid`` ``{"usage":"HPC_Backup","mode":"basic","user_credential":…}``
     - ``{"anoid","anoid_token","share_user"}``
   * - refresh
     - ``GET {storage}anoid?usage=HPC_Backup``, header ``x-anon-share: <share_user>``
     - ``{"anoid","anoid_token"}``
   * - recover
     - ``POST {storage}share/recover`` ``{"usage","user_credential"}``
     - ``{"anoid","anoid_token","share_user"}``

``user_credential`` comes from the native crypto library.

**Settings document** (the JSON above, URL-encoded as a string):

.. list-table::
   :header-rows: 1

   * - Call
     - Request
     - Response
   * - list
     - ``GET {storage}data/property?data_usage=Backup_Sensitive``
     - ``{"data_ids":[…]}``
   * - create
     - ``POST {storage}data/property``
       ``{"data_usage":"Backup_Sensitive","data":{"Backup_Adaptive":"<URL-encoded JSON>"}}``
     - ``{"data_id"}``
   * - update
     - ``PUT {storage}data/property/{data_id}``
       ``{"data":{"Backup_Adaptive":"<URL-encoded JSON>"}}``
     - ignored
   * - read
     - ``GET {storage}data/property/{data_id}``
     - ``{"property_data":{"Backup_Adaptive":"<URL-encoded JSON>"}}`` (URL-decoded on read)
   * - delete
     - ``DELETE {storage}data/property/{data_id}``
     - ignored

Backup lists first and updates ``data_ids[0]``, or creates one when the list is empty.

**Data files**, keyed by file name (``media_data_key``):

.. list-table::
   :header-rows: 1

   * - Call
     - Request
     - Response
   * - list
     - ``GET {storage}media_data``
     - ``{"medias":[{"media_data_key"},…]}``
   * - upload URL
     - ``GET {storage}media_data/{key}/upload_url``
     - ``{"upload_url"}``; 404 → create
   * - create
     - ``POST {storage}media_data`` ``{"media_data_key": key}``
     - ``{"upload_url"}``
   * - upload
     - ``PUT <upload_url>``, raw bytes, ``Content-Type: binary/octet-stream``, no auth headers, 60
       s
     - –
   * - set metadata
     - ``PUT {storage}media_data/{key}/meta_data``
       ``{"meta_data_key":"meta_data_key_value","meta_data":[{"internal_key":"<metadata JSON>"}]}``
     - ignored
   * - get metadata
     - ``GET {storage}media_data/{key}/meta_data``
     - ``[{"internal_key":"…"}]`` (value URL-decoded on read)
   * - download URL
     - ``GET {storage}media_data/{key}/download_url``
     - ``{"download_url"}``
   * - download
     - ``GET <download_url>``, no auth headers, 60 s
     - raw bytes
   * - delete
     - ``DELETE {storage}media_data/{key}``
     - ignored

Order on backup: each file → upload URL (or create) → upload → metadata if the file has any; then
the settings document. A ``401`` re-runs account or anonymous-ID initialization and retries.
