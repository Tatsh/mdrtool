.. _firmware-container-firmware-container-the-bin-upgrade-file:

Firmware container (the ``.bin`` upgrade file)
==============================================

Unverified, and unlike the rest of these docs **not** read from the app: the app never parses this
— it only relays the file to the headphones (:doc:`firmware-update.md <firmware-update>`), and the
device itself validates and decrypts it. The layout below is inferred from inspecting **one**
example file (``*_UPG_enc_secureboot_SAMD.bin``), so field names are guesses and offsets may differ
by model.

Only the plaintext header is described. The payload is encrypted; this project does not decrypt it
and holds no keys for it.

.. _firmware-container-layout:

Layout
------

::

   0x000  signature / hash block   32 bytes, high entropy (covers the rest of the file)
   0x020  padding                  0xFF up to 0x100
   0x100  header records           little-endian tag / length / value (below)
          padding                  0xFF up to the payload boundary
   0x1000 encrypted payload        to EOF (near-random, ~8.0 bits/byte)

The payload boundary (``0x1000`` in the sample) is 0xFF-padded and 4 KiB-aligned; it is also one of
the values in the ``0x11`` record. ``sony_mdr.py fw-header FILE`` prints this header and stops
here.

.. _firmware-container-header-records:

Header records
--------------

Each record is ``tag`` (u16 LE) · ``length`` (u16 LE) · ``value``, with 0xFF padding between
records. Tags seen in the sample:

.. list-table::
   :header-rows: 1

   * - Tag
     - Length
     - Meaning (inferred)
   * - ``0x11``
     - 10
     - metadata; the words include the payload start offset (``0x1000``)
   * - ``0x13``
     - 0x1c
     - a NUL-terminated label string, ``verion_string`` (sic)
   * - ``0x12``
     - 0x7c
     - segment table: a ``count`` (u32), then ``count`` rows of three u32
   * - ``0x14``
     - 0x144
     - per-segment digests: a ``count`` (u32), then ``count`` × 32 bytes

``0x12`` and ``0x14`` both begin with the same count (10 in the sample). The 32-byte digest size
matches SHA-256, consistent with one digest per segment listed in ``0x12``, all in turn covered by
the signature block at ``0x000``. The three columns of a ``0x12`` row look like address / size /
address but are not confirmed.

.. _firmware-container-parser:

Parser
------

``sony_mdr.py fw-header FILE`` walks the header and prints the signature block, each record
(decoding the label, segment table and digest table), and where the encrypted payload starts. It
reads the header only and never touches the payload. End-of-header is detected by the first
implausible tag (> 0xFF) or a record running past EOF — a heuristic, not a documented terminator.

.. _firmware-container-not-the-same-as-infoxml:

Not the same as ``info.xml``
----------------------------

Do not confuse this with the metadata file in
:ref:`firmware-update.md <firmware-update-how-the-app-gets-firmware>`: that one is a ``key:value``
header plus an encrypted XML **body** describing which firmware to fetch. This is the firmware
image that body points at, delivered to the device unchanged by whichever transfer mechanism the
model uses.
