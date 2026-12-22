.. _reset-settings-reset-settings:

Reset settings
==============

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
     - SYSTEM_SET_PARAM, exactly 3 bytes
   * - Result
     - ``F9`` | ``09`` | result
     - SYSTEM_NTFY_PARAM, exactly 3 bytes

**Reset type**:

.. list-table::
   :header-rows: 1

   * - Byte
     - Meaning
   * - ``00``
     - settings only (``SETTINGS_ONLY``)
   * - ``01``
     - factory reset (``FACTORY_RESET``): also clears pairings

**Result**:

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

The left/right errors apply to true-wireless earbuds, which need both sides connected to reset.

The app sends the request only when the device lists ``RESET_SETTINGS`` (``0xF9``) in its support
functions; the sender waits for the ``F9`` notify and treats no reply as success.

.. _reset-settings-v1-devices:

v1 devices
----------

The app cannot reset v1 headphones: v1 table 1 has no reset type, neither v1 table has a reset
command, and the v1 device model always installs a no-op sender. Without the function, the reset
menu shows the app-only variant.

.. _reset-settings-example:

Example
-------

Settings-only reset, as a table-1 frame with seq 0 (see ``docs/transport.md``):

::

   payload   F8 09 00
   frame     3E 0C 00 00 00 00 03 F8 09 00 10 3C

(checksum ``0C + 00 + 00 00 00 03 + F8 + 09 + 00`` = ``0x110`` → ``10``).
