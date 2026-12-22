mdrtool
=============================

.. include:: badges.rst

Control Sony MDR ("Tandem") Bluetooth headphones from the command line.

Browser app
-----------

`mdrtool in the browser <https://tatsh.github.io/mdrtool/webbt/>`_ controls the headphones from a
Chromium-based browser (version 117 or later). Classic Bluetooth headphones connect over RFCOMM
through Web Serial, and headphones paired as LE Audio connect over GATT through Web Bluetooth. The
app supports protocol v2 only and shows only the features each device announces.

Commands
--------

.. click:: mdrtool.main:main
   :prog: mdrtool
   :nested: full

.. only:: html

   .. toctree::
      :maxdepth: 2
      :caption: Protocol reference

      transport
      models
      multipoint
      speak-to-chat
      adaptive-sound-control
      reset-settings
      backup-restore
      voice-guidance
      nc-amb-button
      equalizer
      power-and-common
      playback-and-audio
      system-settings
      firmware-update
      firmware-container
      other-groups
      ble-and-other-transports
      supported-models
      opcodes

   .. toctree::
      :maxdepth: 1

      api
