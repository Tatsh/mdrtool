.. _opcodes-opcode-index:

Opcode index
============

Every opcode of the four MDR command tables (Sound Connect 13.4.0) and
the document that describes it.

.. list-table::
   :header-rows: 1

   * - Table
     - Opcode
     - Name
     - Documented in
   * - v1/table1
     - ``0x00``
     - CONNECT_GET_PROTOCOL_INFO
     - :doc:`models <models>`
   * - v1/table1
     - ``0x01``
     - CONNECT_RET_PROTOCOL_INFO
     - :doc:`models <models>`
   * - v1/table1
     - ``0x02``
     - CONNECT_GET_CAPABILITY_INFO
     - :doc:`models <models>`
   * - v1/table1
     - ``0x03``
     - CONNECT_RET_CAPABILITY_INFO
     - :doc:`models <models>`
   * - v1/table1
     - ``0x04``
     - CONNECT_GET_DEVICE_INFO
     - :doc:`models <models>`
   * - v1/table1
     - ``0x05``
     - CONNECT_RET_DEVICE_INFO
     - :doc:`models <models>`
   * - v1/table1
     - ``0x06``
     - CONNECT_GET_SUPPORT_FUNCTION
     - :doc:`models <models>`
   * - v1/table1
     - ``0x07``
     - CONNECT_RET_SUPPORT_FUNCTION
     - :doc:`models <models>`
   * - v1/table1
     - ``0x10``
     - COMMON_GET_BATTERY_LEVEL
     - :doc:`power-and-common <power-and-common>`
   * - v1/table1
     - ``0x11``
     - COMMON_RET_BATTERY_LEVEL
     - :doc:`power-and-common <power-and-common>`
   * - v1/table1
     - ``0x13``
     - COMMON_NTFY_BATTERY_LEVEL
     - :doc:`power-and-common <power-and-common>`
   * - v1/table1
     - ``0x14``
     - COMMON_GET_UPSCALING_EFFECT
     - :doc:`power-and-common <power-and-common>`
   * - v1/table1
     - ``0x15``
     - COMMON_RET_UPSCALING_EFFECT
     - :doc:`power-and-common <power-and-common>`
   * - v1/table1
     - ``0x17``
     - COMMON_NTFY_UPSCALING_EFFECT
     - :doc:`power-and-common <power-and-common>`
   * - v1/table1
     - ``0x18``
     - COMMON_GET_AUDIO_CODEC
     - :doc:`power-and-common <power-and-common>`
   * - v1/table1
     - ``0x19``
     - COMMON_RET_AUDIO_CODEC
     - :doc:`power-and-common <power-and-common>`
   * - v1/table1
     - ``0x1B``
     - COMMON_NTFY_AUDIO_CODEC
     - :doc:`power-and-common <power-and-common>`
   * - v1/table1
     - ``0x1C``
     - COMMON_GET_BLUETOOTH_DEVICE_INFO
     - :doc:`power-and-common <power-and-common>`
   * - v1/table1
     - ``0x1D``
     - COMMON_RET_BLUETOOTH_DEVICE_INFO
     - :doc:`power-and-common <power-and-common>`
   * - v1/table1
     - ``0x22``
     - COMMON_SET_POWER_OFF
     - :doc:`power-and-common <power-and-common>`
   * - v1/table1
     - ``0x24``
     - COMMON_GET_CONNECTION_STATUS
     - :doc:`power-and-common <power-and-common>`
   * - v1/table1
     - ``0x25``
     - COMMON_RET_CONNECTION_STATUS
     - :doc:`power-and-common <power-and-common>`
   * - v1/table1
     - ``0x27``
     - COMMON_NTFY_CONNECTION_STATUS
     - :doc:`power-and-common <power-and-common>`
   * - v1/table1
     - ``0x28``
     - COMMON_GET_CONCIERGE_DATA
     - :doc:`power-and-common <power-and-common>`
   * - v1/table1
     - ``0x29``
     - COMMON_RET_CONCIERGE_DATA
     - :doc:`power-and-common <power-and-common>`
   * - v1/table1
     - ``0x2E``
     - COMMON_SET_LINK_CONTROL
     - :doc:`power-and-common <power-and-common>`
   * - v1/table1
     - ``0x2F``
     - COMMON_NTFY_LINK_CONTROL
     - :doc:`power-and-common <power-and-common>`
   * - v1/table1
     - ``0x34``
     - UPDT_SET_STATUS
     - :doc:`firmware-update <firmware-update>`
   * - v1/table1
     - ``0x35``
     - UPDT_NTFY_STATUS
     - :doc:`firmware-update <firmware-update>`
   * - v1/table1
     - ``0x36``
     - UPDT_GET_PARAM
     - :doc:`firmware-update <firmware-update>`
   * - v1/table1
     - ``0x37``
     - UPDT_RET_PARAM
     - :doc:`firmware-update <firmware-update>`
   * - v1/table1
     - ``0x40``
     - VPT_GET_CAPABILITY
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0x41``
     - VPT_RET_CAPABILITY
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0x42``
     - VPT_GET_STATUS
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0x43``
     - VPT_RET_STATUS
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0x45``
     - VPT_NTFY_STATUS
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0x46``
     - VPT_GET_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0x47``
     - VPT_RET_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0x48``
     - VPT_SET_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0x49``
     - VPT_NTFY_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0x50``
     - EQEBB_GET_CAPABILITY
     - :doc:`equalizer <equalizer>`
   * - v1/table1
     - ``0x51``
     - EQEBB_RET_CAPABILITY
     - :doc:`equalizer <equalizer>`
   * - v1/table1
     - ``0x52``
     - EQEBB_GET_STATUS
     - :doc:`equalizer <equalizer>`
   * - v1/table1
     - ``0x53``
     - EQEBB_RET_STATUS
     - :doc:`equalizer <equalizer>`
   * - v1/table1
     - ``0x55``
     - EQEBB_NTFY_STATUS
     - :doc:`equalizer <equalizer>`
   * - v1/table1
     - ``0x56``
     - EQEBB_GET_PARAM
     - :doc:`equalizer <equalizer>`
   * - v1/table1
     - ``0x57``
     - EQEBB_RET_PARAM
     - :doc:`equalizer <equalizer>`
   * - v1/table1
     - ``0x58``
     - EQEBB_SET_PARAM
     - :doc:`equalizer <equalizer>`
   * - v1/table1
     - ``0x59``
     - EQEBB_NTFY_PARAM
     - :doc:`equalizer <equalizer>`
   * - v1/table1
     - ``0x5A``
     - EQEBB_GET_EXTENDED_INFO
     - :doc:`equalizer <equalizer>`
   * - v1/table1
     - ``0x5B``
     - EQEBB_RET_EXTENDED_INFO
     - :doc:`equalizer <equalizer>`
   * - v1/table1
     - ``0x60``
     - NCASM_GET_CAPABILITY
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v1/table1
     - ``0x61``
     - NCASM_RET_CAPABILITY
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v1/table1
     - ``0x62``
     - NCASM_GET_STATUS
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v1/table1
     - ``0x63``
     - NCASM_RET_STATUS
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v1/table1
     - ``0x65``
     - NCASM_NTFY_STATUS
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v1/table1
     - ``0x66``
     - NCASM_GET_PARAM
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v1/table1
     - ``0x67``
     - NCASM_RET_PARAM
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v1/table1
     - ``0x68``
     - NCASM_SET_PARAM
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v1/table1
     - ``0x69``
     - NCASM_NTFY_PARAM
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v1/table1
     - ``0x70``
     - SENSE_GET_CAPABILITY
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v1/table1
     - ``0x71``
     - SENSE_RET_CAPABILITY
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v1/table1
     - ``0x74``
     - SENSE_SET_STATUS
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v1/table1
     - ``0x80``
     - OPT_GET_CAPABILITY
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0x81``
     - OPT_RET_CAPABILITY
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0x82``
     - OPT_GET_STATUS
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0x83``
     - OPT_RET_STATUS
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0x84``
     - OPT_SET_STATUS
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0x85``
     - OPT_NTFY_STATUS
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0x86``
     - OPT_GET_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0x87``
     - OPT_RET_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0x89``
     - OPT_NTFY_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0x90``
     - ALERT_GET_CAPABILITY
     - :doc:`system-settings <system-settings>`
   * - v1/table1
     - ``0x91``
     - ALERT_RET_CAPABILITY
     - :doc:`system-settings <system-settings>`
   * - v1/table1
     - ``0x94``
     - ALERT_SET_STATUS
     - :doc:`system-settings <system-settings>`
   * - v1/table1
     - ``0x98``
     - ALERT_SET_PARAM
     - :doc:`system-settings <system-settings>`
   * - v1/table1
     - ``0x99``
     - ALERT_NTFY_PARAM
     - :doc:`system-settings <system-settings>`
   * - v1/table1
     - ``0xA0``
     - PLAY_GET_CAPABILITY
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xA1``
     - PLAY_RET_CAPABILITY
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xA2``
     - PLAY_GET_STATUS
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xA3``
     - PLAY_RET_STATUS
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xA4``
     - PLAY_SET_STATUS
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xA5``
     - PLAY_NTFY_STATUS
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xA6``
     - PLAY_GET_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xA7``
     - PLAY_RET_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xA8``
     - PLAY_SET_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xA9``
     - PLAY_NTFY_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xB0``
     - SPORTS_GET_CAPABILITY
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xB1``
     - SPORTS_RET_CAPABILITY
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xB2``
     - SPORTS_GET_STATUS
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xB3``
     - SPORTS_RET_STATUS
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xB5``
     - SPORTS_NTFY_STATUS
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xB6``
     - SPORTS_GET_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xB7``
     - SPORTS_RET_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xB8``
     - SPORTS_SET_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xB9``
     - SPORTS_NTFY_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xBA``
     - SPORTS_GET_EXTENDED_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xBB``
     - SPORTS_RET_EXTENDED_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xBC``
     - SPORTS_SET_EXTENDED_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xBD``
     - SPORTS_NTFY_EXTENDED_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xC4``
     - LOG_SET_STATUS
     - :doc:`other-groups <other-groups>`
   * - v1/table1
     - ``0xC9``
     - LOG_NTFY_PARAM
     - :doc:`other-groups <other-groups>`
   * - v1/table1
     - ``0xD0``
     - GENERAL_SETTING_GET_CAPABILITY
     - :doc:`system-settings <system-settings>`
   * - v1/table1
     - ``0xD1``
     - GENERAL_SETTING_RET_CAPABILITY
     - :doc:`system-settings <system-settings>`
   * - v1/table1
     - ``0xD2``
     - GENERAL_SETTING_GET_STATUS
     - :doc:`system-settings <system-settings>`
   * - v1/table1
     - ``0xD3``
     - GENERAL_SETTING_RET_STATUS
     - :doc:`system-settings <system-settings>`
   * - v1/table1
     - ``0xD5``
     - GENERAL_SETTING_NTFY_STATUS
     - :doc:`system-settings <system-settings>`
   * - v1/table1
     - ``0xD6``
     - GENERAL_SETTING_GET_PARAM
     - :doc:`system-settings <system-settings>`
   * - v1/table1
     - ``0xD7``
     - GENERAL_SETTING_RET_PARAM
     - :doc:`system-settings <system-settings>`
   * - v1/table1
     - ``0xD8``
     - GENERAL_SETTING_SET_PARAM
     - :doc:`system-settings <system-settings>`
   * - v1/table1
     - ``0xD9``
     - GENERAL_SETTING_NTNY_PARAM
     - :doc:`transport <transport>`
   * - v1/table1
     - ``0xE0``
     - AUDIO_GET_CAPABILITY
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xE1``
     - AUDIO_RET_CAPABILITY
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xE2``
     - AUDIO_GET_STATUS
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xE3``
     - AUDIO_RET_STATUS
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xE5``
     - AUDIO_NTFY_STATUS
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xE6``
     - AUDIO_GET_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xE7``
     - AUDIO_RET_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xE8``
     - AUDIO_SET_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xE9``
     - AUDIO_NTFY_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v1/table1
     - ``0xF0``
     - SYSTEM_GET_CAPABILITY
     - :doc:`system-settings <system-settings>`
   * - v1/table1
     - ``0xF1``
     - SYSTEM_RET_CAPABILITY
     - :doc:`system-settings <system-settings>`
   * - v1/table1
     - ``0xF2``
     - SYSTEM_GET_STATUS
     - :doc:`system-settings <system-settings>`
   * - v1/table1
     - ``0xF3``
     - SYSTEM_RET_STATUS
     - :doc:`system-settings <system-settings>`
   * - v1/table1
     - ``0xF5``
     - SYSTEM_NTFY_STATUS
     - :doc:`system-settings <system-settings>`
   * - v1/table1
     - ``0xF6``
     - SYSTEM_GET_PARAM
     - :doc:`system-settings <system-settings>`
   * - v1/table1
     - ``0xF7``
     - SYSTEM_RET_PARAM
     - :doc:`system-settings <system-settings>`
   * - v1/table1
     - ``0xF8``
     - SYSTEM_SET_PARAM
     - :doc:`system-settings <system-settings>`
   * - v1/table1
     - ``0xF9``
     - SYSTEM_NTFY_PARAM
     - :doc:`system-settings <system-settings>`
   * - v1/table1
     - ``0xFA``
     - SYSTEM_GET_EXTENDED_PARAM
     - :doc:`system-settings <system-settings>`
   * - v1/table1
     - ``0xFB``
     - SYSTEM_RET_EXTENDED_PARAM
     - :doc:`system-settings <system-settings>`
   * - v1/table1
     - ``0xFC``
     - SYSTEM_SET_EXTENDED_PARAM
     - :doc:`system-settings <system-settings>`
   * - v1/table1
     - ``0xFD``
     - SYSTEM_NTFY_EXTENDED_PARAM
     - :doc:`system-settings <system-settings>`
   * - v1/table1
     - ``0xFF``
     - TEST_COMMAND
     - :doc:`transport <transport>`
   * - v1/table2
     - ``0x30``
     - PERIPHERAL_GET_CAPABILITY
     - :doc:`multipoint <multipoint>`
   * - v1/table2
     - ``0x31``
     - PERIPHERAL_RET_CAPABILITY
     - :doc:`multipoint <multipoint>`
   * - v1/table2
     - ``0x32``
     - PERIPHERAL_GET_STATUS
     - :doc:`multipoint <multipoint>`
   * - v1/table2
     - ``0x33``
     - PERIPHERAL_RET_STATUS
     - :doc:`multipoint <multipoint>`
   * - v1/table2
     - ``0x34``
     - PERIPHERAL_SET_STATUS
     - :doc:`multipoint <multipoint>`
   * - v1/table2
     - ``0x35``
     - PERIPHERAL_NTFY_STATUS
     - :doc:`multipoint <multipoint>`
   * - v1/table2
     - ``0x36``
     - PERIPHERAL_GET_PARAM
     - :doc:`multipoint <multipoint>`
   * - v1/table2
     - ``0x37``
     - PERIPHERAL_RET_PARAM
     - :doc:`multipoint <multipoint>`
   * - v1/table2
     - ``0x39``
     - PERIPHERAL_NTFY_PARAM
     - :doc:`multipoint <multipoint>`
   * - v1/table2
     - ``0x3C``
     - PERIPHERAL_SET_EX_PARAM
     - :doc:`multipoint <multipoint>`
   * - v1/table2
     - ``0x3D``
     - PERIPHERAL_NTFY_EX_PARAM
     - :doc:`multipoint <multipoint>`
   * - v1/table2
     - ``0x40``
     - VOICE_GUIDANCE_GET_CAPABILITY
     - :doc:`voice-guidance <voice-guidance>`
   * - v1/table2
     - ``0x41``
     - VOICE_GUIDANCE_RET_CAPABILITY
     - :doc:`voice-guidance <voice-guidance>`
   * - v1/table2
     - ``0x42``
     - VOICE_GUIDANCE_GET_STATUS
     - :doc:`voice-guidance <voice-guidance>`
   * - v1/table2
     - ``0x43``
     - VOICE_GUIDANCE_RET_STATUS
     - :doc:`voice-guidance <voice-guidance>`
   * - v1/table2
     - ``0x44``
     - VOICE_GUIDANCE_SET_STATUS
     - :doc:`voice-guidance <voice-guidance>`
   * - v1/table2
     - ``0x45``
     - VOICE_GUIDANCE_NTFY_STATUS
     - :doc:`voice-guidance <voice-guidance>`
   * - v1/table2
     - ``0x46``
     - VOICE_GUIDANCE_GET_PARAM
     - :doc:`voice-guidance <voice-guidance>`
   * - v1/table2
     - ``0x47``
     - VOICE_GUIDANCE_RET_PARAM
     - :doc:`voice-guidance <voice-guidance>`
   * - v1/table2
     - ``0x48``
     - VOICE_GUIDANCE_SET_PARAM
     - :doc:`voice-guidance <voice-guidance>`
   * - v1/table2
     - ``0x49``
     - VOICE_GUIDANCE_NTFY_PARAM
     - :doc:`voice-guidance <voice-guidance>`
   * - v1/table2
     - ``0xFF``
     - UNKNOWN
     - :doc:`transport <transport>`
   * - v2/table1
     - ``0x00``
     - CONNECT_GET_PROTOCOL_INFO
     - :doc:`models <models>`
   * - v2/table1
     - ``0x01``
     - CONNECT_RET_PROTOCOL_INFO
     - :doc:`models <models>`
   * - v2/table1
     - ``0x02``
     - CONNECT_GET_CAPABILITY_INFO
     - :doc:`models <models>`
   * - v2/table1
     - ``0x03``
     - CONNECT_RET_CAPABILITY_INFO
     - :doc:`models <models>`
   * - v2/table1
     - ``0x04``
     - CONNECT_GET_DEVICE_INFO
     - :doc:`models <models>`
   * - v2/table1
     - ``0x05``
     - CONNECT_RET_DEVICE_INFO
     - :doc:`models <models>`
   * - v2/table1
     - ``0x06``
     - CONNECT_GET_SUPPORT_FUNCTION
     - :doc:`models <models>`
   * - v2/table1
     - ``0x07``
     - CONNECT_RET_SUPPORT_FUNCTION
     - :doc:`models <models>`
   * - v2/table1
     - ``0x0F``
     - GET_TEST
     - :doc:`transport <transport>`
   * - v2/table1
     - ``0x10``
     - COMMON_GET_CAPABILITY
     - :doc:`power-and-common <power-and-common>`
   * - v2/table1
     - ``0x11``
     - COMMON_RET_CAPABILITY
     - :doc:`power-and-common <power-and-common>`
   * - v2/table1
     - ``0x12``
     - COMMON_GET_STATUS
     - :doc:`power-and-common <power-and-common>`
   * - v2/table1
     - ``0x13``
     - COMMON_RET_STATUS
     - :doc:`power-and-common <power-and-common>`
   * - v2/table1
     - ``0x15``
     - COMMON_NTFY_STATUS
     - :doc:`power-and-common <power-and-common>`
   * - v2/table1
     - ``0x18``
     - COMMON_SET_PARAM
     - :doc:`power-and-common <power-and-common>`
   * - v2/table1
     - ``0x19``
     - COMMON_NTFY_PARAM
     - :doc:`power-and-common <power-and-common>`
   * - v2/table1
     - ``0x20``
     - POWER_GET_CAPABILITY
     - :doc:`power-and-common <power-and-common>`
   * - v2/table1
     - ``0x21``
     - POWER_RET_CAPABILITY
     - :doc:`power-and-common <power-and-common>`
   * - v2/table1
     - ``0x22``
     - POWER_GET_STATUS
     - :doc:`power-and-common <power-and-common>`
   * - v2/table1
     - ``0x23``
     - POWER_RET_STATUS
     - :doc:`power-and-common <power-and-common>`
   * - v2/table1
     - ``0x24``
     - POWER_SET_STATUS
     - :doc:`power-and-common <power-and-common>`
   * - v2/table1
     - ``0x25``
     - POWER_NTFY_STATUS
     - :doc:`power-and-common <power-and-common>`
   * - v2/table1
     - ``0x26``
     - POWER_GET_PARAM
     - :doc:`power-and-common <power-and-common>`
   * - v2/table1
     - ``0x27``
     - POWER_RET_PARAM
     - :doc:`power-and-common <power-and-common>`
   * - v2/table1
     - ``0x28``
     - POWER_SET_PARAM
     - :doc:`power-and-common <power-and-common>`
   * - v2/table1
     - ``0x29``
     - POWER_NTFY_PARAM
     - :doc:`power-and-common <power-and-common>`
   * - v2/table1
     - ``0x30``
     - UPDT_GET_CAPABILITY
     - :doc:`firmware-update <firmware-update>`
   * - v2/table1
     - ``0x31``
     - UPDT_RET_CAPABILITY
     - :doc:`firmware-update <firmware-update>`
   * - v2/table1
     - ``0x32``
     - UPDT_GET_STATUS
     - :doc:`firmware-update <firmware-update>`
   * - v2/table1
     - ``0x33``
     - UPDT_RET_STATUS
     - :doc:`firmware-update <firmware-update>`
   * - v2/table1
     - ``0x34``
     - UPDT_SET_STATUS
     - :doc:`firmware-update <firmware-update>`
   * - v2/table1
     - ``0x35``
     - UPDT_NTFY_STATUS
     - :doc:`firmware-update <firmware-update>`
   * - v2/table1
     - ``0x36``
     - UPDT_GET_PARAM
     - :doc:`firmware-update <firmware-update>`
   * - v2/table1
     - ``0x37``
     - UPDT_RET_PARAM
     - :doc:`firmware-update <firmware-update>`
   * - v2/table1
     - ``0x38``
     - UPDT_SET_PARAM
     - :doc:`firmware-update <firmware-update>`
   * - v2/table1
     - ``0x39``
     - UPDT_NTFY_PARAM
     - :doc:`firmware-update <firmware-update>`
   * - v2/table1
     - ``0x3E``
     - UPDT_TRANSFER_DATA
     - :doc:`firmware-update <firmware-update>`
   * - v2/table1
     - ``0x3F``
     - UPDT_NTFY_MESSAGE
     - :doc:`firmware-update <firmware-update>`
   * - v2/table1
     - ``0x40``
     - LEA_GET_CAPABILITY
     - :doc:`other-groups <other-groups>`
   * - v2/table1
     - ``0x41``
     - LEA_RET_CAPABILITY
     - :doc:`other-groups <other-groups>`
   * - v2/table1
     - ``0x42``
     - LEA_GET_STATUS
     - :doc:`other-groups <other-groups>`
   * - v2/table1
     - ``0x43``
     - LEA_RET_STATUS
     - :doc:`other-groups <other-groups>`
   * - v2/table1
     - ``0x45``
     - LEA_NTFY_STATUS
     - :doc:`other-groups <other-groups>`
   * - v2/table1
     - ``0x46``
     - LEA_GET_PARAM
     - :doc:`other-groups <other-groups>`
   * - v2/table1
     - ``0x47``
     - LEA_RET_PARAM
     - :doc:`other-groups <other-groups>`
   * - v2/table1
     - ``0x48``
     - LEA_SET_PARAM
     - :doc:`other-groups <other-groups>`
   * - v2/table1
     - ``0x49``
     - LEA_NTFY_PARAM
     - :doc:`other-groups <other-groups>`
   * - v2/table1
     - ``0x4A``
     - LEA_GET_EXTENDED_PARAM
     - :doc:`other-groups <other-groups>`
   * - v2/table1
     - ``0x4B``
     - LEA_RET_EXTENDED_PARAM
     - :doc:`other-groups <other-groups>`
   * - v2/table1
     - ``0x4C``
     - LEA_SET_EXTENDED_PARAM
     - :doc:`other-groups <other-groups>`
   * - v2/table1
     - ``0x4D``
     - LEA_NTFY_EXTENDED_PARAM
     - :doc:`other-groups <other-groups>`
   * - v2/table1
     - ``0x50``
     - EQEBB_GET_CAPABILITY
     - :doc:`equalizer <equalizer>`
   * - v2/table1
     - ``0x51``
     - EQEBB_RET_CAPABILITY
     - :doc:`equalizer <equalizer>`
   * - v2/table1
     - ``0x52``
     - EQEBB_GET_STATUS
     - :doc:`equalizer <equalizer>`
   * - v2/table1
     - ``0x53``
     - EQEBB_RET_STATUS
     - :doc:`equalizer <equalizer>`
   * - v2/table1
     - ``0x55``
     - EQEBB_NTFY_STATUS
     - :doc:`equalizer <equalizer>`
   * - v2/table1
     - ``0x56``
     - EQEBB_GET_PARAM
     - :doc:`equalizer <equalizer>`
   * - v2/table1
     - ``0x57``
     - EQEBB_RET_PARAM
     - :doc:`equalizer <equalizer>`
   * - v2/table1
     - ``0x58``
     - EQEBB_SET_PARAM
     - :doc:`equalizer <equalizer>`
   * - v2/table1
     - ``0x59``
     - EQEBB_NTFY_PARAM
     - :doc:`equalizer <equalizer>`
   * - v2/table1
     - ``0x5A``
     - EQEBB_GET_EXTENDED_INFO
     - :doc:`equalizer <equalizer>`
   * - v2/table1
     - ``0x5B``
     - EQEBB_RET_EXTENDED_INFO
     - :doc:`equalizer <equalizer>`
   * - v2/table1
     - ``0x60``
     - NCASM_GET_CAPABILITY
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v2/table1
     - ``0x61``
     - NCASM_RET_CAPABILITY
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v2/table1
     - ``0x62``
     - NCASM_GET_STATUS
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v2/table1
     - ``0x63``
     - NCASM_RET_STATUS
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v2/table1
     - ``0x64``
     - NCASM_SET_STATUS
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v2/table1
     - ``0x65``
     - NCASM_NTFY_STATUS
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v2/table1
     - ``0x66``
     - NCASM_GET_PARAM
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v2/table1
     - ``0x67``
     - NCASM_RET_PARAM
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v2/table1
     - ``0x68``
     - NCASM_SET_PARAM
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v2/table1
     - ``0x69``
     - NCASM_NTFY_PARAM
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v2/table1
     - ``0x70``
     - SENSE_GET_CAPABILITY
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v2/table1
     - ``0x71``
     - SENSE_RET_CAPABILITY
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v2/table1
     - ``0x72``
     - SENSE_GET_STATUS
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v2/table1
     - ``0x73``
     - SENSE_RET_STATUS
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v2/table1
     - ``0x74``
     - SENSE_SET_STATUS
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v2/table1
     - ``0x75``
     - SENSE_NTFY_STATUS
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v2/table1
     - ``0x76``
     - SENSE_GET_PARAM
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v2/table1
     - ``0x77``
     - SENSE_RET_PARAM
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v2/table1
     - ``0x78``
     - SENSE_SET_PARAM
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v2/table1
     - ``0x79``
     - SENSE_NTFY_PARAM
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v2/table1
     - ``0x7A``
     - SENSE_GET_EXT_INFO
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v2/table1
     - ``0x7B``
     - SENSE_RET_EXT_INFO
     - :doc:`adaptive-sound-control <adaptive-sound-control>`
   * - v2/table1
     - ``0x80``
     - OPT_GET_CAPABILITY
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0x81``
     - OPT_RET_CAPABILITY
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0x82``
     - OPT_GET_STATUS
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0x83``
     - OPT_RET_STATUS
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0x84``
     - OPT_SET_STATUS
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0x85``
     - OPT_NTFY_STATUS
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0x86``
     - OPT_GET_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0x87``
     - OPT_RET_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0x88``
     - OPT_SET_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0x89``
     - OPT_NTFY_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0x90``
     - ALERT_GET_CAPABILITY
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0x91``
     - ALERT_RET_CAPABILITY
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0x92``
     - ALERT_GET_STATUS
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0x93``
     - ALERT_RET_STATUS
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0x94``
     - ALERT_SET_STATUS
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0x95``
     - ALERT_NTFY_STATUS
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0x98``
     - ALERT_SET_PARAM
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0x99``
     - ALERT_NTFY_PARAM
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0xA0``
     - PLAY_GET_CAPABILITY
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0xA1``
     - PLAY_RET_CAPABILITY
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0xA2``
     - PLAY_GET_STATUS
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0xA3``
     - PLAY_RET_STATUS
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0xA4``
     - PLAY_SET_STATUS
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0xA5``
     - PLAY_NTFY_STATUS
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0xA6``
     - PLAY_GET_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0xA7``
     - PLAY_RET_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0xA8``
     - PLAY_SET_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0xA9``
     - PLAY_NTFY_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0xB0``
     - SAR_AUTO_PLAY_GET_CAPABILITY
     - :doc:`other-groups <other-groups>`
   * - v2/table1
     - ``0xB1``
     - SAR_AUTO_PLAY_RET_CAPABILITY
     - :doc:`other-groups <other-groups>`
   * - v2/table1
     - ``0xB2``
     - SAR_AUTO_PLAY_GET_STATUS
     - :doc:`other-groups <other-groups>`
   * - v2/table1
     - ``0xB3``
     - SAR_AUTO_PLAY_RET_STATUS
     - :doc:`other-groups <other-groups>`
   * - v2/table1
     - ``0xB5``
     - SAR_AUTO_PLAY_NTFY_STATUS
     - :doc:`other-groups <other-groups>`
   * - v2/table1
     - ``0xB6``
     - SAR_AUTO_PLAY_GET_PARAM
     - :doc:`other-groups <other-groups>`
   * - v2/table1
     - ``0xB7``
     - SAR_AUTO_PLAY_RET_PARAM
     - :doc:`other-groups <other-groups>`
   * - v2/table1
     - ``0xB8``
     - SAR_AUTO_PLAY_SET_PARAM
     - :doc:`other-groups <other-groups>`
   * - v2/table1
     - ``0xB9``
     - SAR_AUTO_PLAY_NTFY_PARAM
     - :doc:`other-groups <other-groups>`
   * - v2/table1
     - ``0xC4``
     - LOG_SET_STATUS
     - :doc:`other-groups <other-groups>`
   * - v2/table1
     - ``0xC9``
     - LOG_NTFY_PARAM
     - :doc:`other-groups <other-groups>`
   * - v2/table1
     - ``0xD0``
     - GENERAL_SETTING_GET_CAPABILITY
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0xD1``
     - GENERAL_SETTING_RET_CAPABILITY
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0xD2``
     - GENERAL_SETTING_GET_STATUS
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0xD3``
     - GENERAL_SETTING_RET_STATUS
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0xD5``
     - GENERAL_SETTING_NTFY_STATUS
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0xD6``
     - GENERAL_SETTING_GET_PARAM
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0xD7``
     - GENERAL_SETTING_RET_PARAM
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0xD8``
     - GENERAL_SETTING_SET_PARAM
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0xD9``
     - GENERAL_SETTING_NTNY_PARAM
     - :doc:`transport <transport>`
   * - v2/table1
     - ``0xE0``
     - AUDIO_GET_CAPABILITY
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0xE1``
     - AUDIO_RET_CAPABILITY
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0xE2``
     - AUDIO_GET_STATUS
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0xE3``
     - AUDIO_RET_STATUS
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0xE4``
     - AUDIO_SET_STATUS
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0xE5``
     - AUDIO_NTFY_STATUS
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0xE6``
     - AUDIO_GET_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0xE7``
     - AUDIO_RET_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0xE8``
     - AUDIO_SET_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0xE9``
     - AUDIO_NTFY_PARAM
     - :doc:`playback-and-audio <playback-and-audio>`
   * - v2/table1
     - ``0xF0``
     - SYSTEM_GET_CAPABILITY
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0xF1``
     - SYSTEM_RET_CAPABILITY
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0xF2``
     - SYSTEM_GET_STATUS
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0xF3``
     - SYSTEM_RET_STATUS
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0xF4``
     - SYSTEM_SET_STATUS
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0xF5``
     - SYSTEM_NTFY_STATUS
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0xF6``
     - SYSTEM_GET_PARAM
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0xF7``
     - SYSTEM_RET_PARAM
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0xF8``
     - SYSTEM_SET_PARAM
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0xF9``
     - SYSTEM_NTFY_PARAM
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0xFA``
     - SYSTEM_GET_EXT_PARAM
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0xFB``
     - SYSTEM_RET_EXT_PARAM
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0xFC``
     - SYSTEM_SET_EXT_PARAM
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0xFD``
     - SYSTEM_NTFY_EXT_PARAM
     - :doc:`system-settings <system-settings>`
   * - v2/table1
     - ``0xFF``
     - UNKNOWN
     - :doc:`transport <transport>`
   * - v2/table2
     - ``0x06``
     - CONNECT_GET_SUPPORT_FUNCTION
     - :doc:`models <models>`
   * - v2/table2
     - ``0x07``
     - CONNECT_RET_SUPPORT_FUNCTION
     - :doc:`models <models>`
   * - v2/table2
     - ``0x20``
     - POWER_GET_CAPABILITY
     - :doc:`power-and-common <power-and-common>`
   * - v2/table2
     - ``0x21``
     - POWER_RET_CAPABILITY
     - :doc:`power-and-common <power-and-common>`
   * - v2/table2
     - ``0x22``
     - POWER_GET_STATUS
     - :doc:`power-and-common <power-and-common>`
   * - v2/table2
     - ``0x23``
     - POWER_RET_STATUS
     - :doc:`power-and-common <power-and-common>`
   * - v2/table2
     - ``0x24``
     - POWER_SET_STATUS
     - :doc:`power-and-common <power-and-common>`
   * - v2/table2
     - ``0x25``
     - POWER_NTFY_STATUS
     - :doc:`power-and-common <power-and-common>`
   * - v2/table2
     - ``0x26``
     - POWER_GET_PARAM
     - :doc:`power-and-common <power-and-common>`
   * - v2/table2
     - ``0x27``
     - POWER_RET_PARAM
     - :doc:`power-and-common <power-and-common>`
   * - v2/table2
     - ``0x28``
     - POWER_SET_PARAM
     - :doc:`power-and-common <power-and-common>`
   * - v2/table2
     - ``0x29``
     - POWER_NTFY_PARAM
     - :doc:`power-and-common <power-and-common>`
   * - v2/table2
     - ``0x30``
     - PERI_GET_CAPABILITY
     - :doc:`multipoint <multipoint>`
   * - v2/table2
     - ``0x31``
     - PERI_RET_CAPABILITY
     - :doc:`multipoint <multipoint>`
   * - v2/table2
     - ``0x32``
     - PERI_GET_STATUS
     - :doc:`multipoint <multipoint>`
   * - v2/table2
     - ``0x33``
     - PERI_RET_STATUS
     - :doc:`multipoint <multipoint>`
   * - v2/table2
     - ``0x34``
     - PERI_SET_STATUS
     - :doc:`multipoint <multipoint>`
   * - v2/table2
     - ``0x35``
     - PERI_NTFY_STATUS
     - :doc:`multipoint <multipoint>`
   * - v2/table2
     - ``0x36``
     - PERI_GET_PARAM
     - :doc:`multipoint <multipoint>`
   * - v2/table2
     - ``0x37``
     - PERI_RET_PARAM
     - :doc:`multipoint <multipoint>`
   * - v2/table2
     - ``0x38``
     - PERI_SET_PARAM
     - :doc:`multipoint <multipoint>`
   * - v2/table2
     - ``0x39``
     - PERI_NTFY_PARAM
     - :doc:`multipoint <multipoint>`
   * - v2/table2
     - ``0x3C``
     - PERI_SET_EXTENDED_PARAM
     - :doc:`multipoint <multipoint>`
   * - v2/table2
     - ``0x3D``
     - PERI_NTFY_EXTENDED_PARAM
     - :doc:`multipoint <multipoint>`
   * - v2/table2
     - ``0x40``
     - VOICE_GUIDANCE_GET_CAPABILITY
     - :doc:`voice-guidance <voice-guidance>`
   * - v2/table2
     - ``0x41``
     - VOICE_GUIDANCE_RET_CAPABILITY
     - :doc:`voice-guidance <voice-guidance>`
   * - v2/table2
     - ``0x42``
     - VOICE_GUIDANCE_GET_STATUS
     - :doc:`voice-guidance <voice-guidance>`
   * - v2/table2
     - ``0x43``
     - VOICE_GUIDANCE_RET_STATUS
     - :doc:`voice-guidance <voice-guidance>`
   * - v2/table2
     - ``0x44``
     - VOICE_GUIDANCE_SET_STATUS
     - :doc:`voice-guidance <voice-guidance>`
   * - v2/table2
     - ``0x45``
     - VOICE_GUIDANCE_NTFY_STATUS
     - :doc:`voice-guidance <voice-guidance>`
   * - v2/table2
     - ``0x46``
     - VOICE_GUIDANCE_GET_PARAM
     - :doc:`voice-guidance <voice-guidance>`
   * - v2/table2
     - ``0x47``
     - VOICE_GUIDANCE_RET_PARAM
     - :doc:`voice-guidance <voice-guidance>`
   * - v2/table2
     - ``0x48``
     - VOICE_GUIDANCE_SET_PARAM
     - :doc:`voice-guidance <voice-guidance>`
   * - v2/table2
     - ``0x49``
     - VOICE_GUIDANCE_NTFY_PARAM
     - :doc:`voice-guidance <voice-guidance>`
   * - v2/table2
     - ``0x4A``
     - VOICE_GUIDANCE_GET_EXTENDED_PARAM
     - :doc:`voice-guidance <voice-guidance>`
   * - v2/table2
     - ``0x4B``
     - VOICE_GUIDANCE_RET_EXTENDED_PARAM
     - :doc:`voice-guidance <voice-guidance>`
   * - v2/table2
     - ``0x50``
     - SAFE_LISTENING_GET_CAPABILITY
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x51``
     - SAFE_LISTENING_RET_CAPABILITY
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x52``
     - SAFE_LISTENING_GET_STATUS
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x53``
     - SAFE_LISTENING_RET_STATUS
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x54``
     - SAFE_LISTENING_SET_STATUS
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x55``
     - SAFE_LISTENING_NTFY_STATUS
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x56``
     - SAFE_LISTENING_GET_PARAM
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x57``
     - SAFE_LISTENING_RET_PARAM
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x58``
     - SAFE_LISTENING_SET_PARAM
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x59``
     - SAFE_LISTENING_NTFY_PARAM
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x5A``
     - SAFE_LISTENING_GET_EXTENDED_PARAM
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x5B``
     - SAFE_LISTENING_RET_EXTENDED_PARAM
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x60``
     - LEA_GET_CAPABILITY
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x61``
     - LEA_RET_CAPABILITY
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x62``
     - LEA_GET_STATUS
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x63``
     - LEA_RET_STATUS
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x65``
     - LEA_NTFY_STATUS
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x66``
     - LEA_GET_PARAM
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x67``
     - LEA_RET_PARAM
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x68``
     - LEA_SET_PARAM
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x69``
     - LEA_NTFY_PARAM
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x70``
     - PARTY_GET_CAPABILITY
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x71``
     - PARTY_RET_CAPABILITY
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x72``
     - PARTY_GET_STATUS
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x73``
     - PARTY_RET_STATUS
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x74``
     - PARTY_SET_STATUS
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x75``
     - PARTY_NTFY_STATUS
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x76``
     - PARTY_GET_PARAM
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x77``
     - PARTY_RET_PARAM
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x78``
     - PARTY_SET_PARAM
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x79``
     - PARTY_NTFY_PARAM
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x7C``
     - PARTY_SET_EXTENDED_PARAM
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0x7D``
     - PARTY_NTFY_EXTENDED_PARAM
     - :doc:`other-groups <other-groups>`
   * - v2/table2
     - ``0xF0``
     - SYSTEM_GET_CAPABILITY
     - :doc:`system-settings <system-settings>`
   * - v2/table2
     - ``0xF1``
     - SYSTEM_RET_CAPABILITY
     - :doc:`system-settings <system-settings>`
   * - v2/table2
     - ``0xF2``
     - SYSTEM_GET_STATUS
     - :doc:`system-settings <system-settings>`
   * - v2/table2
     - ``0xF3``
     - SYSTEM_RET_STATUS
     - :doc:`system-settings <system-settings>`
   * - v2/table2
     - ``0xF4``
     - SYSTEM_SET_STATUS
     - :doc:`system-settings <system-settings>`
   * - v2/table2
     - ``0xF5``
     - SYSTEM_NTFY_STATUS
     - :doc:`system-settings <system-settings>`
   * - v2/table2
     - ``0xF6``
     - SYSTEM_GET_PARAM
     - :doc:`system-settings <system-settings>`
   * - v2/table2
     - ``0xF7``
     - SYSTEM_RET_PARAM
     - :doc:`system-settings <system-settings>`
   * - v2/table2
     - ``0xF8``
     - SYSTEM_SET_PARAM
     - :doc:`system-settings <system-settings>`
   * - v2/table2
     - ``0xF9``
     - SYSTEM_NTFY_PARAM
     - :doc:`system-settings <system-settings>`
   * - v2/table2
     - ``0xFA``
     - SYSTEM_GET_EXTENDED_PARAM
     - :doc:`system-settings <system-settings>`
   * - v2/table2
     - ``0xFB``
     - SYSTEM_RET_EXTENDED_PARAM
     - :doc:`system-settings <system-settings>`
   * - v2/table2
     - ``0xFC``
     - SYSTEM_SET_EXTENDED_PARAM
     - :doc:`system-settings <system-settings>`
   * - v2/table2
     - ``0xFD``
     - SYSTEM_NTFY_EXTENDED_PARAM
     - :doc:`system-settings <system-settings>`
   * - v2/table2
     - ``0xFF``
     - UNKNOWN
     - :doc:`transport <transport>`
