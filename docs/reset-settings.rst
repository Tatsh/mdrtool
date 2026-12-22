.. _reset-settings-reset-settings-issue-162:

Reset settings (issue #162)
===========================

Unverified against hardware; read from Sound Connect 13.4.0.

Reset is in the **SYSTEM** group of **command table 1** (``DATA_MDR``, ``0x0C``), v2, inquired type
**``0x09``** ``RESET_SETTINGS``.

.. list-table::
   :header-rows: 1

   * - Message
     - Bytes
     - Source
   * - Request
     - ``F8`` | ``09`` | reset type
     - ``on0/a2`` (SYSTEM_SET_PARAM, exactly 3 bytes)
   * - Result
     - ``F9`` | ``09`` | result
     - ``on0/u`` (SYSTEM_NTFY_PARAM, exactly 3 bytes)

**Reset type** (``ResetType``):

.. list-table::
   :header-rows: 1

   * - Byte
     - Meaning
   * - ``00``
     - settings only (``SETTINGS_ONLY``)
   * - ``01``
     - factory reset (``FACTORY_RESET``): also clears pairings (the app's factory-reset screen,
       ``resetsettings/view/b``, lists ``Reset_Factory_Label_Pairing``)

**Result** (``ResetResult``):

.. list-table::
   :header-rows: 1

   * - Byte
     - Meaning
   * - ``00``
     - success
   * - ``01``
     - error: left earbud not connected
   * - ``02``
     - error: right earbud not connected

The left/right errors apply to true-wireless earbuds, which need both sides connected to reset (the
app shows ``RESET_SETTINGS_FAILED_L_CONNECTION`` / ``..._R_CONNECTION`` dialogs for them).

The app sends the request only when the device lists ``FunctionType.RESET_SETTINGS`` (``0xF9``) in
its support functions (``tableset2/p.O``, checked in ``a60/l1``); the sender is ``m30/c``, which
waits for the ``u`` notify and treats no reply as success.

.. _reset-settings-v1-devices:

v1 devices
----------

The app cannot reset v1 headphones: v1 table 1 ``SystemInquiredType`` has no reset type, neither v1
table has a reset command, and the v1 device model (``z50/s0``) always installs the no-op sender
``features/resetsettings/a``. Without the function, the reset menu shows the app-only variant
(``Reset_Settings_AppOnly_Title``, ``resetsettings/view/d.Ad``).

.. _reset-settings-example:

Example
-------

Settings-only reset, as a table-1 frame with seq 0 (see ``docs/transport.md``):

::

   payload   F8 09 00
   frame     3E 0C 00 00 00 00 03 F8 09 00 10 3C

(checksum ``0C + 00 + 00 00 00 03 + F8 + 09 + 00`` = ``0x110`` → ``10``).
