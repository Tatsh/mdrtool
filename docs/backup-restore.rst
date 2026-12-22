.. _backup-restore-backuprestore-settings-issue-163:

Backup/restore settings (issue #163)
====================================

Unverified against hardware; read from Sound Connect 13.4.0.

**There is no backup or restore command in the headphone protocol, and the app's backup does not
contain headphone settings.** The app's feature is called "Settings Take Over"
(``application.settingstakeover``; screens ``StoBackupActivity``, ``StoBackupRestoreActivity``,
``StoBackupRestoreSelectionActivity``; phases in ``StoPhase``; logic in
``j2objc/application/settingstakeover``). It backs up and syncs the **app's own settings and data**
to Sony's cloud under the user's Sony account (production host ``hc.sens.bda.ndmdhs.com``):

- **Backup**: ``u.l()`` builds the settings document from the app's local stores.
  ``StoDataProcessor`` uploads it, plus data files, through ``jp.co.sony.backup``.

- **Restore / sync**: ``StoDataProcessor`` downloads it (``jp.co.sony.retrieve``). ``u.D()`` writes
  each category back to the local store **only if that category's ``last_modified_time`` differs**
  from the local one. Data files are written by ``u.F``/``u.G``/``u.H``/``u.I``/``u.J``.

- Nothing in ``StoController``, ``StoDataProcessor`` or ``u`` sends a Tandem command. The only
  device data it reads is the **cached** support-function reply of each registered headphone
  (``StoDataProcessor.Z``/``a0``/``u0``, via the capability store). It uses that to decide whether
  Adaptive Sound Control data is worth backing up:

  - v1 (store key 0): function ``AUTO_NC_ASM``;

  - v2 (store key 1): ``AUTO_NCASM`` or ``ADAPTIVE_CONTROL_WITH_PARAMETER_NOTIFICATION``
    (``cq.h``).

The native library ``libbackupcrypto.so`` (Java side
``com.sony.songpal.mdr.crypto.BackupNativeCipher``) only supplies keys for the cloud account's
tokens: ``nGetBDARefreshTokenEncryptionKey``, ``nGetBDAUserCredential``,
``nGetMdcimRefreshTokenEncryptionKey``. It does not touch the headphones. These are Sony's embedded
secrets; they were deliberately not extracted, and a local client does not need them.

.. _backup-restore-what-the-app-backs-up:

What the app backs up
---------------------

The settings document is JSON (``settingstakeover/y.l()``, parsed by ``y.b``). Top level:
``sto_data_format_version`` (1), ``last_update_time`` (ms), and one object per category. Each
category has ``format_version`` and ``last_modified_time``; the other keys are listed below.

.. list-table::
   :header-rows: 1

   * - JSON key
     - Class
     - Keys
     - Read from (backup) / written to (restore)
   * - ``fw_update_settings_data``
     - ``i``
     - ``fw_auto_update_on_off`` (bool), ``fw_auto_download_setting`` (``FwAutoDownloadState`` tag)
     - ``settingstakeover.m.d()`` / ``.b()``; restored with ``m.a()`` / ``m.c()``
   * - ``ia_setting_data``
     - ``t``
     - timestamp only; the data are the files below
     - immersive-audio (360 Reality Audio) store ``earcapture.j2objc.immersiveaudio.k``
   * - ``asc_settings_data``
     - ``g`` (format 2)
     - ``is_asc_enabled``, ``is_asc_opt_enabled``, ``is_place_learning_enabled``,
       ``is_activity_recognition_enabled``, ``is_notification_sound_enabled``;
       ``auto_nc_asm_persistent_data`` (one object per activity ``long_stay``, ``walk``, ``run``,
       ``vehicle``, from ``IshinAct``); ``asc_place_array`` (``palce_id`` [sic], ``place_type``,
       ``place_name``, ``latitude``, ``longitude``, ``geo_fence_radius_size``);
       ``asc_place_settings_persistent_array``
     - ``adaptivesoundcontrol.p`` via ``settingstakeover.f.k()``; restored with ``f.w(...)``
   * - ``asc_opt_settings_data``
     - ``a``
     - ``asc_opt_enabled``
     - ``p.I()``; restored with ``f.j().F0()``
   * - ``yh_settings_data``
     - ``g1``, ``k1`` (format 2)
     - ``yh_record_enabled``, ``yh_visualize_enabled`` ("Your Headphones" listening history)
     - ``g1.b()`` (``cu.j0``), ``listeninghistory.x2.g()``; restored with ``g1.d()``, ``x2.n()``
   * - ``sl_settings_data``
     - ``a0``
     - ``sl_setting`` (Safe Listening on/off), ``sl_sensitive_mode``
       (``SlConstant.WhoStandardLevel`` name)
     - ``ct.c.g()`` / ``.h()``; restored with ``ct.c.q()`` / ``.r()``
   * - ``svc_settings_data``
     - ``h1``
     - ``is_svc_mode`` (Safe Volume Control)
     - ``lt.b.e()`` (built with ``application.safevolumecontrol`` in ``jt.k``); restored with
       ``lt.b.h()``
   * - ``sbl_settings_data``
     - ``x``
     - ``sbl_settings``: a JSON string (default ``{}``), below
     - ``nl.l.a()`` / ``.b()``: Scene-based Listening (Auto Play shared kernel,
       ``kmp.autoplay.core.sharedkernel``)

Each object under ``auto_nc_asm_persistent_data`` (``application.autoncasm.a``) holds ``enabled``,
``ncAsmEffect``, ``ncAsmMode``, ``ncType``, ``ncValue``, ``asmType``, ``asmId``, ``asmValue``,
``asmRangeMin``, ``asmRangeMax``, ``asmRangeStep``, ``noiseAdaptiveOnOffValue`` and
``noiseAdaptiveSensitivity``. These are the NC/ambient values that Adaptive Sound Control applies
per activity (see :doc:`adaptive-sound-control.md <adaptive-sound-control>`). They are the nearest
thing to a headphone setting in the backup, but they live in the app and go to the headphones only
when ASC switches.

**SBL** is **Scene-based Listening**: the app's ``Discover_Tips_Sbl_*`` strings name the feature
"Scene-based Listening" (``res/values/strings.xml``, e.g.
``Discover_Tips_Sbl_Quick_Access_Error_Screen_Description``). ``sbl_settings`` is produced by
``kmp.autoplay.core.repos.backupAndRestoreRepo.BackupAndRestoreRepoImpl``: one flat JSON object
whose keys are the Auto Play preferences on its whitelist (``backupAndRestoreRepo/i``: the scene
settings under each ``SceneID`` storage key, ``autoplay.repo.commute.homemyplace``,
``.destinationmyplace``, ``.forwardstationnotification``, ``.backwardstationnotification``,
``.commuting.dayofweek``, ``autoplay.os.notification.app.resource.list``,
``autoplay.repo.settings.silent_mode_key``, ``.timesignal_active_key``,
``autoplay.repo.startaday.settings``, ``autoplay.repo.oobe.complete.hp``, ``.speaker``,
``autoplay.repo.musicbuddy.music_buddy_enabled_key``, ``autoplay.migration.storageversion``), each
holding its boolean, int or string value, plus ``autoplay.backup.environments`` (a JSON string
``{"OS": …, "AppVersion": …}``) and ``autoplay.vnos.backup.data`` (a string,
``backupAndRestoreRepo/l.b``). Restore is skipped when the backup's ``AppVersion`` is newer than
the running app (``BackupAndRestoreRepoImpl``, ``backupAndRestoreRepo/d``).

Data files uploaded with the document (``iq0.a`` name + bytes + metadata, ``StoDataProcessor``
lines 848–872):

.. list-table::
   :header-rows: 1

   * - File name
     - Content
     - Metadata (JSON)
     - Source
   * - ``backupfile_brir*`` (every such file in the app's ``files/multi_hrtf/``)
     - 360 Reality Audio personalisation (BRIR/HRTF) files as received from Sony's HRTF service;
       stored and uploaded byte for byte, never parsed (``gi/a.c``, ``.k``)
     - none
     - ``u.j()`` / ``u.F()``
   * - ``backupfile_brir_h13``
     - older single BRIR blob, used when the list above is empty: ``gi/a.n`` returns the legacy
       ``files/hrtf`` file (Base64 MIME text) and ``StoDataProcessor`` uploads it decoded
     - none
     - ``u.i()`` / ``u.G()``
   * - ``yh_backup_file``
     - Your Headphones listening-record database file
     - ``j1``: ``format_version``, ``last_modified_time``, ``total_usage_time``,
       ``device_name_array`` (``[{"device_name": …}]``)
     - ``u.r()``, ``u.s()`` / ``u.I()``
   * - ``sl_realm_backup_file``
     - Safe Listening database file
     - ``z``: ``format_version``, ``last_modified_time``
     - ``u.m()``, ``u.n()`` / ``u.H()``
   * - ``yh_visualization_backup_file``
     - Your Headphones visualisation-filter database file
     - ``i1``: ``format_version``, ``last_modified_time``
     - ``u.v()``, ``u.w()`` / ``u.J()``

The three database files are whole database files, in the engine selected per feature by ``fd0.b``
(preference ``SCA_Database_State_<feature>``, default ``REALM``):

- **Realm** (``nk0/f``, ``nk0/g``): the Realm file itself; ``format_version`` is the Realm schema
  version (``YhDataUtil`` / ``SlRealmConstant`` / ``YhVisualizeDataUtil`` ``SCHEMA`` ordinal + 1;
  Safe Listening ``SlRealmConstant.f41631a`` = ``VERSION_4`` → 4).

- **SQLite** (SQLDelight; ``yourheadphones/data/x2`` ``your_headphones.db``, ``t3``
  ``yh_visualize_filter.db``, ``nk0/e`` Safe Listening): the SQLite file. ``nk0/e`` accepts a
  restored Safe Listening file only if ``PRAGMA integrity_check`` returns ``ok`` and it has tables
  ``sl_device``, ``sl_log_data``, ``sl_current_data``, ``sl_connection_record``.

On restore, ``d2.c`` / ``j3.c`` treat a Your Headphones file whose ``format_version`` equals the
last Realm schema (``VERSION_5`` / ``VERSION_3``) as Realm and convert it to SQLite (``x2.b``,
"restoring Realm to SQLite"); any other version is restored as SQLite directly.

**The selection screen does not choose categories.** ``StoBackupRestoreSelectionActivity`` offers
two choices for when the phone and the cloud both have newer data (``BackupRestoreData`` compares
the categories' ``last_modified_time``):

- keep the phone's data: ``R.id.localLayout`` → ``BackupRestoreSelectionType.Backup``;

- keep the cloud's data: ``R.id.externalLayout`` → ``Restore``.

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

All HTTPS, JSON bodies, 20 s timeout unless noted (``gq0/*`` use cases, client ``ns0/a``/``ns0/b``;
method names ``r`` DELETE, ``t``/``v`` GET, ``x`` POST, ``z``/``B``/``C`` PUT). Constants from
``ScaMdcimBDAInfoImplementation``. Embedded client IDs and the native user credential are not
reproduced.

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

**Headers** (``fq0/d``): every storage call sends ``x-api-version: v1``, ``Content-Type`` and
``Accept`` ``application/json``. File (``media_data``) and anonymous-ID calls add
``Authorization: Bearer <access token>``; settings (``data/property``) calls instead send
``x-anon-anoid`` and ``x-anon-anoid_token``.

**Sony account**: OAuth 2 authorization code with PKCE; ``POST {auth}token`` with
``grant_type=authorization_code&code=…&redirect_uri=…&client_id=…&code_verifier=…``, refreshed with
``grant_type=refresh_token`` (form-encoded; ``os0/h``, ``os0/g``); ``POST {auth}revoke`` on
sign-out (``os0/i``). The returned ``access_token`` is the Bearer token (``os0/e``, ``os0/k.a``).

**Anonymous ID** (``jp.co.sony.bda.ui.initialize.b``):

.. list-table::
   :header-rows: 1

   * - Call
     - Request
     - Response
   * - create (``gq0/n``)
     - ``POST {storage}anoid`` ``{"usage":"HPC_Backup","mode":"basic","user_credential":…}``
     - ``{"anoid","anoid_token","share_user"}``
   * - refresh (``gq0/k``)
     - ``GET {storage}anoid?usage=HPC_Backup``, header ``x-anon-share: <share_user>``
     - ``{"anoid","anoid_token"}``
   * - recover (``gq0/j``)
     - ``POST {storage}share/recover`` ``{"usage","user_credential"}``
     - ``{"anoid","anoid_token","share_user"}``

``user_credential`` comes from ``libbackupcrypto.so`` (``BackupNativeCipher``, ``gj0/b.o``).

**Settings document** (the JSON above, URL-encoded as a string):

.. list-table::
   :header-rows: 1

   * - Call
     - Request
     - Response
   * - list (``gq0/c``)
     - ``GET {storage}data/property?data_usage=Backup_Sensitive``
     - ``{"data_ids":[…]}``
   * - create (``gq0/l``)
     - ``POST {storage}data/property``
       ``{"data_usage":"Backup_Sensitive","data":{"Backup_Adaptive":"<URL-encoded JSON>"}}``
     - ``{"data_id"}``
   * - update (``gq0/p``)
     - ``PUT {storage}data/property/{data_id}``
       ``{"data":{"Backup_Adaptive":"<URL-encoded JSON>"}}``
     - ignored
   * - read (``gq0/d``)
     - ``GET {storage}data/property/{data_id}``
     - ``{"property_data":{"Backup_Adaptive":"<URL-encoded JSON>"}}`` (``retrieve/d`` URL-decodes
       it)
   * - delete (``gq0/a``)
     - ``DELETE {storage}data/property/{data_id}``
     - ignored

Backup lists first and updates ``data_ids[0]``, or creates one when the list is empty
(``backup/b.o``).

**Data files**, keyed by file name (``media_data_key``):

.. list-table::
   :header-rows: 1

   * - Call
     - Request
     - Response
   * - list (``gq0/e``)
     - ``GET {storage}media_data``
     - ``{"medias":[{"media_data_key"},…]}``
   * - upload URL (``gq0/h``)
     - ``GET {storage}media_data/{key}/upload_url``
     - ``{"upload_url"}``; 404 → create
   * - create (``gq0/m``)
     - ``POST {storage}media_data`` ``{"media_data_key": key}``
     - ``{"upload_url"}``
   * - upload (``backup/d``)
     - ``PUT <upload_url>``, raw bytes, ``Content-Type: binary/octet-stream``, no auth headers, 60
       s
     - –
   * - set metadata (``gq0/o``)
     - ``PUT {storage}media_data/{key}/meta_data``
       ``{"meta_data_key":"meta_data_key_value","meta_data":[{"internal_key":"<metadata JSON>"}]}``
     - ignored
   * - get metadata (``gq0/g``)
     - ``GET {storage}media_data/{key}/meta_data``
     - ``[{"internal_key":"…"}]`` (``retrieve/d`` URL-decodes the value)
   * - download URL (``gq0/f``)
     - ``GET {storage}media_data/{key}/download_url``
     - ``{"download_url"}``
   * - download (``retrieve/a``)
     - ``GET <download_url>``, no auth headers, 60 s
     - raw bytes
   * - delete (``gq0/b``)
     - ``DELETE {storage}media_data/{key}``
     - ignored

Order on backup (``backup/b``): each file → upload URL (or create) → upload → metadata if the file
has any; then the settings document. A ``401`` re-runs account or anonymous-ID initialization and
retries.
