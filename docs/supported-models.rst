.. _supported-models-supported-models:

Supported models
================

Every product Sony lists as compatible with **Sony | Sound Connect** 13.4.0, with its protocol
generation, transports, firmware-update path and the evidence for each value. Unverified against
hardware by this project; hardware captures cited below were made by other projects.

**Short version.** The app carries no product list: Sony's compatible-models page names 56
products, and the app learns everything else from the device (``CONNECT_*``,
:doc:`models.md <models>`). Every product on the list speaks MDR, the only device protocol the app
sends (``DATA_MDR``, ``DATA_MDR_NO2``, ``LARGE_DATA_MDR``), over RFCOMM or, when paired as LE Audio,
over GATT (INZONE Buds has no classic audio profile). Speakers
use the same v2 tables as headphones plus table-2 ``PARTY`` and the speaker ``SYSTEM`` types.
Counts: 19 over-ear, 19 earbuds, 6 neckband, 2 gaming, 4 speakers, 4 party speakers, 2 neck
speakers; 26 v2, 9 v1, 21 read on hardware (HV-1).

.. _supported-models-sources:

Sources
-------

.. list-table::
   :header-rows: 1

   * - Key
     - Source
     - Kind
   * - US
     - Sony,
       `"Sony | Sound Connect" app compatible models <https://www.sony.com/electronics/support/articles/00346846>`__,
       "As of May 2026",
       `archived 2026-08-22 <http://web.archive.org/web/20260822083448/https://www.sony.com/electronics/support/articles/00346846>`__
     - Sony docs
   * - UK
     - Same article on sony.co.uk, "As of February 2026",
       `archived 2026-04-21 <http://web.archive.org/web/20260421163439/https://www.sony.co.uk/electronics/support/articles/00346846>`__:
       identical except it lacks 1000X THE COLLEXION
     - Sony docs
   * - HG
     - Sony help guides on ``helpguide.sony.net`` (per product, URLs in
       :ref:`Help-guide facts <supported-models-help-guide-facts>`)
     - Sony docs
   * - GB
     - Gadgetbridge at ``fa2d43ff0`` (2026-12-20): coordinators, capture comments, git history
     - external-hardware
   * - PF
     - `Omega-Destroyer/PairFree <https://github.com/Omega-Destroyer/PairFree/tree/29a89bfcad628f4bc7c57b6d9bae848be78d5055/data/sony/reports>`__
       ``data/sony/reports/*.txt`` at ``29a89bf``: user device reports with raw ``CONNECT_*``
       replies
     - external-hardware
   * - ncr
     - `ncr/omarchy-headphones PROTOCOL.md <https://github.com/ncr/omarchy-headphones/blob/a342576091b6c62deb84c007ad58bae988bbf7c5/PROTOCOL.md>`__
       at ``a342576``
     - external-hardware
   * - SHC
     - SonyHeadphonesClient (``ext/shc``, ``5620e8e``): WH-1000XM3 only, v1 UUID
       (``Client/Constants.h``)
     - external-hardware
   * - code
     - the app's bundled data (13.4.0)
     - code / resource

Model images and names come from the cloud (``model_info_list_for_debug.json``).

.. _supported-models-product-table:

Product table
-------------

Columns: **Gen** = table set / protocol generation (v1 = RFCOMM ``96CC203E-…``, 4-byte
``RET_PROTOCOL_INFO``; v2 = RFCOMM ``956C7B26-…``, 8-byte reply, :doc:`models.md <models>`).
**Version** = captured ``RET_PROTOCOL_INFO`` version (firmware in brackets). **Transports**: RFCOMM
= MDR over classic SPP; GATT = MDR over BLE (``5b833e20-…``), taken when the device is paired as LE
Audio or, on Xperia QTI LE Audio phones, when it carries the ``443cce33-…`` SDP marker
(:ref:`ble-and-other-transports.md <ble-and-other-transports-when-the-app-uses-gatt-instead-of-rfcomm>`);
BLE (``LE_…``) = the device has a BLE side under that name, used by Auto Play / Sound AR; LE Audio
= LC3 audio, managed through the ``LEA``/``AUDIO`` types. A row
without "LE Audio" is a product whose Sony guide names only classic codecs
(:ref:`LE Audio and codecs <supported-models-le-audio-and-codecs-headphones>`); a v2 row without
"GATT" has its GATT availability in HV-5. **FW** = update library: v2 picks it from the
support-function list (``32``/``34``/``35``/``36`` or MTK voice guidance → MTK, ``30`` → Tandem,
``38`` → Music Center app); v1 uses CSR below protocol ``4000``, else the module in ``UPDT``
``UPDATE_METHOD`` (:doc:`firmware-update.md <firmware-update>`). **Ev** = evidence: C
code, R resource, X external-hardware, S Sony docs. ``HV-n`` = row n of
:ref:`Hardware verification <supported-models-hardware-verification>`.

.. _supported-models-headphones-sony-headphones:

Headphones (Sony: "Headphones")
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - #
     - Model
     - Category
     - Gen
     - Version
     - Transports
     - FW
     - Ev
     - Sources
   * - 1
     - 1000X THE COLLEXION (WH-1000XX)
     - over-ear
     - v2
     - HV-2
     - RFCOMM; BLE (``LE_1000X THE COLLEXION``); LE Audio + Auracast receive
     - HV-3
     - C S
     - US; HG ``mdr/2998`` (H019 LE Audio, H030 Auracast, H053 LC3); ad ModelId ``31`` MDR_WH,
       model ``0D``; Auto Play is v2-only (``B1``)
   * - 2
     - LinkBuds (WF-L900)
     - earbuds
     - v2
     - ``02001000`` (1.0.3)
     - RFCOMM; BLE (``LE_LinkBuds``)
     - HV-3
     - X C S
     - US; GB capture ``01 00 02 00 10 00 00 00``; firmware-server update-info ID ``5630981``
   * - 3
     - LinkBuds Clip (WF-LC900)
     - earbuds
     - v2
     - HV-2
     - RFCOMM; BLE (``LE_LinkBuds Clip``); LE Audio HV-4
     - HV-3
     - C S
     - US; HG ``mdr/2999`` (SBC, AAC only)
   * - 4
     - LinkBuds Fit (WF-LS910N)
     - earbuds
     - v2
     - HV-2
     - RFCOMM; BLE; LE Audio
     - HV-3
     - C S
     - US; HG LE Audio, LC3; model code ``YY2975``; in-app LE Audio switch, protocol < ``03003030``
   * - 5
     - LinkBuds Open (WF-L910)
     - earbuds
     - v2
     - HV-2
     - RFCOMM; BLE; LE Audio
     - HV-3
     - C S
     - US; HG LE Audio, LC3; model code ``YY2964``; in-app LE Audio switch, protocol < ``03003031``
   * - 6
     - LinkBuds S (WF-LS900N)
     - earbuds
     - v2
     - ``03000007`` (2.0.2)
     - RFCOMM; BLE; LE Audio
     - HV-3
     - X C S
     - US; HG LE Audio, LC3; GB ``01 00 03 00 00 07 00 00``; in-app LE Audio switch list, model
       code ``YY2950``; firmware-server ID ``1300112``
   * - 7
     - LinkBuds UC (WF-L900UC)
     - earbuds
     - v2
     - HV-2
     - RFCOMM; BLE (``LE_LinkBuds UC``)
     - HV-3
     - C S
     - US
   * - 8
     - MDR-XB950B1
     - over-ear
     - HV-1
     - HV-2
     - RFCOMM
     - HV-3
     - S
     - US
   * - 9
     - MDR-XB950N1
     - over-ear
     - HV-1
     - HV-2
     - RFCOMM
     - HV-3
     - S
     - US
   * - 10
     - ULT WEAR (WH-ULT900N)
     - over-ear
     - v2
     - HV-2
     - RFCOMM; LE Audio HV-4
     - HV-3
     - X S
     - US; GB: NCASM type ``17`` (ambient sound control 2) and quick access are v2-only; HG
       ``mdr/2981`` (SBC, AAC, LDAC)
   * - 11
     - WF-1000X
     - earbuds
     - v1
     - HV-2
     - RFCOMM; GAIA RFCOMM ``7B265B0E-…``
     - CSR
     - C S
     - US; CSR TWS update flag; firmware 2.0.0 special case
   * - 12
     - WF-1000XM3
     - earbuds
     - v1
     - HV-2
     - RFCOMM
     - HV-3
     - C X S
     - US; keep-alive without ``TANDEM_KEEP_ALIVE`` (table set 1); GB added it 2022-05-14
       (``b46b1278b``), before GB had v2 (``8fdfbfa97``)
   * - 13
     - WF-1000XM4
     - earbuds
     - v2
     - ``01000000`` (1.1.5)
     - RFCOMM
     - HV-3
     - X C S
     - US; GB ``01 00 01 00 00 00 00 00``; firmware-server ID ``1301211``; debug asset
       ``model_id 0x32``, ``model_number 0x03`` (R)
   * - 14
     - WF-1000XM5
     - earbuds
     - v2
     - ``03001004`` (2.0.1), ``03003018`` (6.1.0)
     - RFCOMM; GATT; LE Audio
     - MTK
     - X C S
     - US; HG LE Audio, LC3; GB ``01 00 03 00 10 04 00 00``; PF ``WF-1000XM5_6.1.0.txt``
       (``01 00 03 00 30 18 00 00``, table-1 function ``34`` = MTK auto update), PF
       ``…_le-audio.txt`` (GATT route on a Galaxy S24 Ultra; LE-session functions ``47``–``4C``,
       ``4E``, ``4F``, table-2 ``6F``; both lists carry ``40``, ``42``, ``44``, table-2 ``60``,
       ``61``, ``63``); model code ``YY2963``, in-app LE Audio switch protocol < ``03003029``
   * - 15
     - WF-1000XM6
     - earbuds
     - v2
     - HV-2
     - RFCOMM; BLE; LE Audio
     - HV-3
     - X C S
     - US; HG LE Audio (F025), LC3; PF ``WF-1000XM6_0.11.2.txt`` (table set 2, EQEBB type ``04``);
       model code ``YY2985``, in-app LE Audio switch protocol < ``03003033``
   * - 16
     - WF-C500
     - earbuds
     - v2
     - ``02000001`` (1.0.4)
     - RFCOMM
     - MTK
     - X R S
     - US; PF ``WF-C500_1.0.4.txt`` (``01 00 02 00 00 01 00 00``; function ``32`` = MTK); GB: dual
       battery not supported by v1; debug asset ``model_id 0x32``, ``model_number 0x4``
   * - 17
     - WF-C510
     - earbuds
     - v2
     - HV-2
     - RFCOMM
     - HV-3
     - X S
     - US; GB: dual battery and ambient sound control 2 (v2-only)
   * - 18
     - WF-C700N
     - earbuds
     - v2
     - HV-2
     - RFCOMM
     - HV-3
     - X S
     - US; GB: dual battery and ambient sound control 2
   * - 19
     - WF-C710N
     - earbuds
     - v2
     - HV-2
     - RFCOMM; BLE (``LE_WF-C710N`` per earbud); LE Audio HV-4
     - HV-3
     - X S
     - US; GB: dual battery and ambient sound control 2 (name pattern skips "a separate
       LE_WF-C710N" per earbud); HG ``mdr/2986sa`` (SBC, AAC)
   * - 20
     - WF-H800
     - earbuds
     - v1
     - HV-2
     - RFCOMM
     - HV-3
     - C S
     - US; keep-alive without ``TANDEM_KEEP_ALIVE`` (table set 1); EQ firmware gate "2.0.0"
   * - 21
     - WF-SP700N
     - earbuds
     - v1
     - HV-2
     - RFCOMM; GAIA RFCOMM
     - CSR
     - C S
     - US; CSR TWS update flag
   * - 22
     - WF-SP800N
     - earbuds
     - v1
     - ``7000`` (1.0.1)
     - RFCOMM
     - HV-3
     - X S
     - US; GB ``01 00 70 00``
   * - 23
     - WF-SP900
     - earbuds
     - HV-1
     - HV-2
     - RFCOMM
     - HV-3
     - S
     - US
   * - 24
     - WH-1000XM2
     - over-ear
     - v1
     - HV-2
     - RFCOMM
     - HV-3
     - X S
     - US; GB added it 2022-10-20 (``1dca05485``) while GB had only v1; v2 arrived 2022-10-22
       (``8fdfbfa97``)
   * - 25
     - WH-1000XM3
     - over-ear
     - v1
     - ``4010``
     - RFCOMM
     - HV-3
     - X S
     - US; GB ``01 00 40 10``; SHC (v1 UUID only)
   * - 26
     - WH-1000XM4
     - over-ear
     - v1
     - ``7000`` (3.0.1)
     - RFCOMM
     - HV-3
     - X S
     - US; ncr ``01 00 70 00`` (v1 UUID); PF ``WH-1000XM4_3.0.1.txt``
       (``connect_ret_protocol_info 00 70 00``, series ``30`` PREMIUM, v1 function ``30``
       FW_UPDATE); model code ``YY2943``, used for speak-to-chat tips
   * - 27
     - WH-1000XM5
     - over-ear
     - v2
     - ``03000000`` (1.1.3), ``03002016``
     - RFCOMM; BLE (``LE_WH-1000XM5``)
     - HV-3
     - X C S
     - US; GB ``01 00 03 00 00 00 00 00``; ncr ``01 00 03 00 20 16 00 00``; model code ``YY2954``
   * - 28
     - WH-1000XM6
     - over-ear
     - v2
     - ``03003001``, ``03003013``
     - RFCOMM; BLE; LE Audio + Auracast receive
     - HV-3
     - C S
     - US; HG ``mdr/2984`` (LE Audio, Auracast, LC3); the app renames MODEL_NAME to ``WH-1000XM6``
       for exactly these versions; model code ``YY2984``, in-app LE Audio switch protocol <
       ``03003032``
   * - 29
     - WH-CH520
     - over-ear
     - v2
     - ``03001001``
     - RFCOMM
     - HV-3
     - X S
     - US; ncr ``01 00 03 00 10 01 00 00``
   * - 30
     - WH-CH700N
     - over-ear
     - HV-1
     - HV-2
     - RFCOMM
     - HV-3
     - S
     - US
   * - 31
     - WH-CH720N
     - over-ear
     - v2
     - ``03001002``
     - RFCOMM
     - HV-3
     - X S
     - US; ncr ``01 00 03 00 10 02 00 00``, UUID ``956c7b26-…``; GB
   * - 32
     - WH-H800
     - over-ear
     - HV-1
     - HV-2
     - RFCOMM
     - HV-3
     - S
     - US
   * - 33
     - WH-H810
     - over-ear
     - HV-1
     - HV-2
     - RFCOMM
     - HV-3
     - C S
     - US; EQ firmware gate "2.0.2" (both table sets)
   * - 34
     - WH-H900N
     - over-ear
     - HV-1
     - HV-2
     - RFCOMM
     - HV-3
     - S
     - US
   * - 35
     - WH-H910N
     - over-ear
     - HV-1
     - HV-2
     - RFCOMM
     - HV-3
     - C S
     - US; EQ firmware gate "2.0.2"
   * - 36
     - WH-XB700
     - over-ear
     - HV-1
     - HV-2
     - RFCOMM
     - HV-3
     - S
     - US
   * - 37
     - WH-XB900N
     - over-ear
     - HV-1
     - HV-2
     - RFCOMM
     - HV-3
     - S
     - US
   * - 38
     - WH-XB910N
     - over-ear
     - HV-1
     - HV-2
     - RFCOMM
     - HV-3
     - S
     - US
   * - 39
     - WI-1000X
     - neckband
     - HV-1
     - HV-2
     - RFCOMM
     - HV-3
     - S
     - US
   * - 40
     - WI-1000XM2
     - neckband
     - HV-1
     - HV-2
     - RFCOMM
     - HV-3
     - C S
     - US; EQ firmware gate "2.0.2"
   * - 41
     - WI-C100
     - neckband
     - HV-1
     - HV-2
     - RFCOMM
     - HV-3
     - X S
     - US; GB (capabilities exist in both GB implementations)
   * - 42
     - WI-C600N
     - neckband
     - HV-1
     - HV-2
     - RFCOMM
     - HV-3
     - S
     - US
   * - 43
     - WI-H700
     - neckband
     - HV-1
     - HV-2
     - RFCOMM
     - HV-3
     - S
     - US
   * - 44
     - WI-SP600N
     - neckband
     - v1
     - ``4010``
     - RFCOMM
     - HV-3
     - X C S
     - US; GB ``01 00 40 10``; general setting 1 shown as assignable button

.. _supported-models-gaming-headphones-sony-gaming-headphones:

Gaming headphones (Sony: "Gaming Headphones")
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - #
     - Model
     - Category
     - Gen
     - Version
     - Transports
     - FW
     - Ev
     - Sources
   * - 45
     - INZONE Buds (WF-G700N)
     - earbuds (gaming)
     - v2
     - HV-2
     - GATT (LE-paired route); LE Audio only (USB transceiver otherwise); RFCOMM HV-5
     - HV-3
     - C S
     - US; HG ``mdr/2977`` (LC3 only; TMAP/GMAP/CSIP/MCP/VCP/CCP, no classic audio profile); ad
       model ID ``34`` MDR_WF_G; model series ``90`` GAMING, assignable
       ``GAME_UP``/``CHAT_UP``/``MIC_MUTE``, preset ``CHAT_MIX``, table-1 ``43``
       TWS_SUPPORTS_LEA_UNI_LEA_BROAD (LE Audio without A2DP) and table-2 ``F9`` mic on/off exist
       only in v2
   * - 46
     - INZONE H9 II (WH-G910N)
     - over-ear (gaming)
     - v2
     - HV-2
     - RFCOMM; LE Audio
     - HV-3
     - C S
     - US; HG ``mdr/2987`` (LE Audio, SBC/AAC/LC3); ad model ID ``35`` MDR_WH_G; same v2-only
       gaming values

.. _supported-models-wireless-speakers-sony-wireless-speakers:

Wireless speakers (Sony: "Wireless Speakers")
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - #
     - Model
     - Category
     - Gen
     - Version
     - Transports
     - FW
     - Ev
     - Sources
   * - 47
     - BRAVIA Theatre U (HT-AN7)
     - other (neck speaker)
     - HV-1
     - HV-2
     - RFCOMM
     - HV-3
     - S
     - US; HG ``ht/7861`` (Headphones Connect feature list, Speaker Add)
   * - 48
     - LinkBuds Speaker (SRS-LS1)
     - speaker
     - v2
     - HV-2
     - RFCOMM; BLE (``LE_LinkBuds Speaker``)
     - HV-3
     - C S
     - US; HG ``speaker/7863``; ad ModelId ``01`` PAS_SRS, model ``1A``; Auto Play (``B1``) and
       link auto switch for speaker (table-2 ``F7``) exist only in v2
   * - 49
     - SRS-NS7
     - other (neck speaker)
     - HV-1
     - HV-2
     - RFCOMM
     - HV-3
     - S
     - US; HG ``speaker/srs-ns7`` (Headphones Connect feature list)
   * - 50
     - ULT FIELD 1 (SRS-ULT10)
     - speaker
     - HV-1
     - HV-2
     - RFCOMM
     - HV-3
     - S
     - US; HG ``speaker/7862`` (Sound Connect after a Music Center update)
   * - 51
     - ULT FIELD 3 (SRS-ULT30)
     - speaker
     - v2
     - ``03003005`` (4100)
     - RFCOMM
     - MTK (``36``, AC check)
     - X S
     - US; PF ``ULT-FIELD-3_4100.txt`` (lists in U3); HG ``speaker/7866``
   * - 52
     - ULT FIELD 5 (SRS-ULT50)
     - speaker
     - v2
     - ``03003003`` (5600)
     - RFCOMM
     - MTK (``36``, AC check)
     - X S
     - US; PF ``ULT-FIELD-5_5600.txt``; HG ``speaker/7859``
   * - 53
     - ULT FIELD 7 (SRS-ULT70)
     - party speaker
     - HV-1
     - HV-2
     - RFCOMM
     - HV-3
     - S
     - US; HG ``speaker/7858`` (Music Center + Fiestable guide; Sound Connect after a Music Center
       update)
   * - 54
     - ULT TOWER 9 (SRS-ULT900)
     - party speaker
     - v2
     - HV-2
     - RFCOMM
     - HV-3
     - S C
     - US; HG ``speaker/7864`` lists Sound Connect DJ Control / Party Light / Karaoke, TV Sound
       Booster, OPTICAL/USB switching; their MDR types (PARTY table 2, OPT ``31``, SYSTEM table-2
       ``0C``) exist only in v2
   * - 55
     - ULT TOWER 9AC (SRS-ULT900AC)
     - party speaker
     - v2
     - HV-2
     - RFCOMM
     - HV-3
     - S C
     - US; HG ``speaker/7865`` (same app list as ULT TOWER 9); same v2-only types
   * - 56
     - ULT TOWER 10 (SRS-ULT1000)
     - party speaker
     - HV-1
     - HV-2
     - RFCOMM
     - HV-3
     - S
     - US; HG ``speaker/7857`` (Music Center + Fiestable guide; Sound Connect after a Music Center
       update)

Totals: 56 products. Category: over-ear 19, earbuds 19, neckband 6, gaming 2 (1 earbuds, 1
over-ear), speaker 4, party speaker 4, other (neck speaker) 2. Generation: v2 26, v1 9, HV-1 21.
"Over-ear" here means every headband model (``WH-``, ``MDR-``, Sony ad category ``31`` MDR_WH);
Sony's list and guides do not split on-ear from over-ear.

.. _supported-models-model-identifiers-in-the-app:

Model identifiers in the app
----------------------------

The app never switches on a product name for protocol decisions; these are the places that name or
identify products, and what each one controls.

.. list-table::
   :header-rows: 1

   * - Mechanism
     - Keys
     - Products
     - Controls
   * - BLE device-name table
     - BLE name with ``LE_``
     - LinkBuds, LinkBuds S, WH-1000XM5, LinkBuds UC, WF-1000XM5, LinkBuds Speaker, LinkBuds Open,
       LinkBuds Fit, WH-1000XM6, WF-1000XM6, LinkBuds Clip, 1000X THE COLLEXION
     - Auto Play device profile
   * - advertisement model table
     - ad model number, ad model ID (from cloud)
     - see :ref:`Auto Play model IDs <supported-models-auto-play-model-ids>`
     - same profiles, looked up by ID
   * - model-name hash table
     - SHA-256 of the reported model name, matched against a "pet name" hash and a model-code hash
     - WF-1000XM5, LinkBuds Open, LinkBuds Fit, WH-1000XM6, WF-1000XM6, WH-1000XM4, WH-1000XM5,
       WH-1000XM4C (code ``YY3013``)
     - see :ref:`LE Audio model gates <supported-models-le-audio-model-gates>`
   * - LE Audio trial-dialog hash list
     - 20 SHA-256 values
     - pet names LinkBuds S, WF-1000XM5, LinkBuds Open, LinkBuds Fit, WH-1000XM6, WF-1000XM6; codes
       ``YY2950``, ``YY2963``, ``YY2964``, ``YY2975``, ``YY2984``, ``YY2985``, ``YY3005``,
       ``YY3006``, ``YY3008``, ``YY3009``; four more pet-name hashes match no name on US/UK
       (prefixes ``ea56aee0``, ``93da810d``, ``903a2600``, ``efb9db88``)
     - trial dialog when switching to an LE Audio connection mode
   * - EQ firmware gate
     - model name + firmware
     - WI-1000XM2, WH-H910N, WH-H810 (> 2.0.2), WF-H800 (> 2.0.0), WF-1000XM3 (> 3.0.0), WH-1000XM4
       (any)
     - flag passed to the EQ state sender
   * - keep-alive model list
     - model name
     - WF-1000XM3, WF-H800
     - keep-alive without ``TANDEM_KEEP_ALIVE``
   * - CSR update-flag list
     - model name
     - WF-1000X, WF-SP700N
     - CSR TWS update flag
   * - general-setting-1 button list
     - model name
     - WI-SP600N
     - general setting 1 shown as assignable button
   * - MODEL_NAME fix-up
     - protocol version / name
     - WH-1000XM6
     - MODEL_NAME fix-ups (:doc:`models.md <models>`)
   * - firmware-server request IDs
     - model name
     - WF-1000XM4, LinkBuds, LinkBuds S
     - firmware-server request IDs
   * - help-link / chatbot
     - model name
     - WF-1000XM5, WF-1000XM6
     - help links / chatbot
   * - advertisement ModelId byte
     - ad byte
     - categories only: PAS (``00``–``03``: TEST, SRS, HT, LSPX), HAS (``10``–``14``), HA
       (``20``–``29``), MDR (``30`` TEST, ``31`` WH, ``32`` WF, ``33`` WI, ``34`` WF_G, ``35``
       WH_G), DMP (``40``–``41``), TV (``50``–``51``)
     - advertisement category
       (:ref:`ble-and-other-transports.md <ble-and-other-transports-sony-advertisements>`)

Model codes were recovered by hashing ``[A-Z]{2}[0-9]{4}``; pet names by hashing the US/UK names
(plain, upper/lower case, ``LE_``, ``"Sony "`` prefixes, without hyphens or spaces).

.. _supported-models-auto-play-model-ids:

Auto Play model IDs
~~~~~~~~~~~~~~~~~~~

Each entry pairs an ad model number with the advertisement ModelId byte. The app looks a device up
by ID or by name and resolves both to the same Auto Play profile:

.. list-table::
   :header-rows: 1

   * - Enum
     - Ad model number
     - Ad ModelId
     - Product
   * - ``D0532``
     - ``05``
     - ``32`` MDR_WF
     - LinkBuds
   * - ``D0632``
     - ``06``
     - ``32``
     - LinkBuds S
   * - ``D0732``
     - ``07``
     - ``32``
     - LinkBuds UC
   * - ``D0731``
     - ``07``
     - ``31`` MDR_WH
     - WH-1000XM5
   * - ``D0932``
     - ``09``
     - ``32``
     - WF-1000XM5
   * - ``D0A32``
     - ``0A``
     - ``32``
     - LinkBuds Open
   * - ``D0B32``
     - ``0B``
     - ``32``
     - LinkBuds Fit
   * - ``D0B31``
     - ``0B``
     - ``31``
     - WH-1000XM6
   * - ``D0E32``
     - ``0E``
     - ``32``
     - WF-1000XM6
   * - ``D0F32``
     - ``0F``
     - ``32``
     - LinkBuds Clip
   * - ``D0D31``
     - ``0D``
     - ``31``
     - 1000X THE COLLEXION
   * - ``S1A01``
     - ``1A``
     - ``01`` PAS_SRS
     - LinkBuds Speaker

Debug asset ``model_info_list_for_debug.json`` agrees with the scheme: WF-1000XM4 =
``model_id 0x32``, ``model_number 0x03``; WF-C500 = ``0x32``, ``0x4``.

Each profile defines a button-tap pair and minimum service versions per Auto Play music service.
LinkBuds Speaker: taps DOUBLE / DOUBLE_LONG; Amazon Music and QQ Music ``0x0200`` (enabled),
NetEase, Kugou, YouTube Music ``0x9999`` (disabled). WH-1000XM5: DOUBLE / LONG; Amazon ``0x0150``,
QQ/NetEase/Kugou ``0x0140``, YouTube Music ``0x0152``, all enabled.

.. _supported-models-le-audio-model-gates:

LE Audio model gates
~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Gate
     - Rule
     - Effect
   * - In-app LE Audio switch needs newer firmware
     - true when name matches and protocol version < threshold: WF-1000XM5 ``03003029``, LinkBuds
       Fit ``03003030``, LinkBuds Open ``03003031``, WH-1000XM6 ``03003032``, WF-1000XM6
       ``03003033``
     - opens the OS LE Audio switch guide (``GUIDE_OS_LE_AUDIO_SWITCH``)
   * - LE Audio trial dialog
     - reported name hash is in the trial-dialog list
     - trial dialog before switching to an LE Audio connection mode
   * - Old-LEA versions
     - versions ``03000010``–``03000013``, ``03000018``, ``03001004``, ``03002000`` (see
       :doc:`models.md <models>`)
     - LE Audio environment checks
   * - Speak-to-chat tips
     - WH-1000XM4 or WH-1000XM5
     - touch-panel tips card

.. _supported-models-help-guide-facts:

Help-guide facts
----------------

Sony help guides (``helpguide.sony.net``, English), fetched 2026-12-21. Speaker features map to MDR
types as given; every type has a layout in the linked document.

.. _supported-models-speakers-and-neck-speakers:

Speakers and neck speakers
~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Product
     - Guide's app
     - Features Sony lists for the app (page)
     - MDR type of each feature
     - Doc
   * - ULT FIELD 3
     - Sound Connect
     - update, voice guide, connection quality, power off, Battery Care, BT standby, auto power
       off, STAMINA, multipoint, codec/battery/Stereo Pair/Party Connect state, EQ,
       playback/volume, Easy pairing, Party (DJ Control)
       (`TP1001870462 <https://helpguide.sony.net/speaker/7866/v1/en/contents/TP1001870462.html>`__)
     - UPDT; VOICE_GUIDANCE; AUDIO ``00``; POWER T1/T2; PERI; COMMON ``02``, ``06`` special mode;
       EQEBB; PLAY; PARTY ``00``/``03``
     - :doc:`firmware-update.md <firmware-update>`, :doc:`voice-guidance.md <voice-guidance>`,
       :doc:`playback-and-audio.md <playback-and-audio>`,
       :doc:`power-and-common.md <power-and-common>`, :doc:`multipoint.md <multipoint>`,
       :doc:`equalizer.md <equalizer>`, :doc:`other-groups.md <other-groups>`
   * - ULT FIELD 5
     - Sound Connect
     - ULT FIELD 3 list + Lighting, BT / AUDIO IN switching, Party (DJ Control / Party Light)
       (`TP1001870521 <https://helpguide.sony.net/speaker/7859/v1/en/contents/TP1001870521.html>`__)
     - \+ SYSTEM T2 ``0E`` lighting, ``0C`` function change, PARTY ``01`` illumination
     - :doc:`system-settings.md <system-settings>`, :doc:`other-groups.md <other-groups>`
   * - ULT TOWER 9
     - Sound Connect
     - ULT FIELD 5 list + touch-panel backlight auto-off, BT / OPTICAL IN / AUDIO IN / USB
       switching, TV Sound Booster (with "Adjust synchronization with TV audio"), Party (DJ Control
       / Party Light / Karaoke)
       (`TP1001834245 <https://helpguide.sony.net/speaker/7864/v1/en/contents/TP1001834245.html>`__;
       `TP1001834195 <https://helpguide.sony.net/speaker/7864/v1/en/contents/TP1001834195.html>`__)
     - \+ POWER T1 ``0F`` backlight, OPT ``31`` TV sound booster, PARTY ``02``/``04``/``05``
       karaoke, SYSTEM T2 ``0D`` USB browser
     - :doc:`power-and-common.md <power-and-common>`,
       :doc:`playback-and-audio.md <playback-and-audio>`, :doc:`other-groups.md <other-groups>`,
       :doc:`system-settings.md <system-settings>`
   * - ULT TOWER 9AC
     - Sound Connect
     - ULT TOWER 9 list without Battery Care / STAMINA
       (`TP1001834289 <https://helpguide.sony.net/speaker/7865/v1/en/contents/TP1001834289.html>`__)
     - same minus STAMINA, caring charge
     - same
   * - LinkBuds Speaker
     - Sound Connect
     - update, voice guide, Quick Access, Service Link, connection quality, power off, Battery
       Care, BT standby, auto power off, multipoint, version/codec/DSEE/battery, DSEE, EQ,
       playback/volume, Auto Switch with linked headphones, Auto Play, Easy pairing
       (`TP1001670492 <https://helpguide.sony.net/speaker/7863/v1/en/contents/TP1001670492.html>`__);
       Stereo Pair
       (`TP1001670478 <https://helpguide.sony.net/speaker/7863/v1/en/contents/TP1001670478.html>`__);
       Swift Pair
       (`TP1001670468 <https://helpguide.sony.net/speaker/7863/v1/en/contents/TP1001670468.html>`__)
     - \+ SYSTEM T2 ``09`` link auto switch for speaker, AUDIO ``01``/``0B`` DSEE, SAR_AUTO_PLAY,
       SYSTEM T1 ``0D`` quick access
     - :doc:`system-settings.md <system-settings>`,
       :doc:`playback-and-audio.md <playback-and-audio>`, :doc:`other-groups.md <other-groups>`
   * - ULT FIELD 1
     - Music Center ("compatible with Sound Connect since April 2025" after a Music Center update,
       `index <https://helpguide.sony.net/speaker/7862/v1/en/index.html>`__)
     - Stereo Pair, EQ, STAMINA, Auto Standby, connection quality, update, battery
       (`TP1001477521 <https://helpguide.sony.net/speaker/7862/v1/en/contents/TP1001477521.html>`__)
     - EQEBB, POWER, AUDIO, UPDT
     - as above
   * - ULT FIELD 7
     - Music Center + Fiestable (same note,
       `index <https://helpguide.sony.net/speaker/7858/v1/en/index.html>`__)
     - Party Connect, Stereo Pair, EQ, STAMINA, Battery Care, BT standby, Illumination, BT / AUDIO
       IN / USB switching, multipoint, update, Sound Field Optimization
       (`TP1001286036 <https://helpguide.sony.net/speaker/7858/v1/en/contents/TP1001286036.html>`__);
       Fiestable: DJ Control, Illumination, Motion Control, Karaoke, Voice Control, Party Light
       (`TP1001286038 <https://helpguide.sony.net/speaker/7858/v1/en/contents/TP1001286038.html>`__)
     - PARTY ``00``–``05``, SYSTEM T2 ``0C``/``0D``/``0E``, OPT ``30`` sound field
     - as above
   * - ULT TOWER 10
     - Music Center + Fiestable (same note,
       `index <https://helpguide.sony.net/speaker/7857/v1/en/index.html>`__)
     - Party Connect, Stereo Pair, EQ, backlight, Illumination, BT / OPTICAL / AUDIO IN / USB
       switching, TV Sound Booster, TV sync, multipoint, update
       (`TP1001283594 <https://helpguide.sony.net/speaker/7857/v1/en/contents/TP1001283594.html>`__);
       Fiestable: DJ Control, Illumination, Motion Control, Karaoke, Party Light
       (`TP1001283597 <https://helpguide.sony.net/speaker/7857/v1/en/contents/TP1001283597.html>`__)
     - PARTY, SYSTEM T2, OPT ``31``
     - as above
   * - BRAVIA Theatre U (HT-AN7)
     - Headphones Connect
     - EQ, 360 Reality Audio, codec, playback/volume, update, auto power off, multipoint,
       notification volume, initialise
       (`TP1001309098 <https://helpguide.sony.net/ht/7861/v1/en/contents/TP1001309098.html>`__);
       Speaker Add
       (`TP1001326156 <https://helpguide.sony.net/ht/7861/v1/en/contents/TP1001326156.html>`__)
     - EQEBB, AUDIO, PLAY, UPDT, POWER, PERI (disable reason ``01`` SPEAKER_ADD_IN_USE),
       VOICE_GUIDANCE, SYSTEM ``09`` reset
     - :doc:`multipoint.md <multipoint>` and as above
   * - SRS-NS7
     - Headphones Connect
     - EQ, 360 Reality Audio, codec, playback, update, auto power off, initialise
       (`TP1000432565 <https://helpguide.sony.net/speaker/srs-ns7/v1/en/contents/TP1000432565.html>`__)
     - EQEBB, AUDIO, PLAY, UPDT, POWER, SYSTEM reset
     - as above

For ULT FIELD 1, ULT FIELD 7 and ULT TOWER 10 the English guide still describes Music Center and
Fiestable; the MDR column maps those features to the v2 type that carries the same feature in Sound
Connect, and HV-1/HV-3 read which ones the speaker announces. Motion Control and Voice Control
(Fiestable) have no MDR type in Sound Connect 13.4.0. 360 Reality Audio setup in the app is the
``earcapture`` ear-photo upload, which is not Bluetooth
(:ref:`ble-and-other-transports.md <ble-and-other-transports-everything-else>`). No speaker or
neck-speaker guide mentions LE Audio or Auracast.

.. _supported-models-le-audio-and-codecs-headphones:

LE Audio and codecs (headphones)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Product
     - LE Audio
     - Auracast
     - Codecs, BT version
     - Pages
   * - 1000X THE COLLEXION
     - yes
     - receive
     - SBC, AAC, LDAC, LC3
     - `H019 <https://helpguide.sony.net/mdr/2998/v1/en/contents/H019_Switching_between_Classic_Audio_and_LE_Audio_connections_with_an_Android_smartphone.html>`__,
       `H030 <https://helpguide.sony.net/mdr/2998/v1/en/contents/H030_Sharing_music_with_Auracast_broadcast_audio.html>`__,
       `H053 <https://helpguide.sony.net/mdr/2998/v1/en/contents/H053_Supported_codecs.html>`__
   * - INZONE Buds
     - yes, LE Audio only (or USB transceiver)
     - —
     - LC3 only; BT 5.3; TMAP/GMAP/CSIP/MCP/VCP/CCP
     - `TP1001273054 <https://helpguide.sony.net/mdr/2977/v1/en/contents/TP1001273054.html>`__,
       `TP1001273102 <https://helpguide.sony.net/mdr/2977/v1/en/contents/TP1001273102.html>`__
   * - INZONE H9 II
     - yes
     - —
     - SBC, AAC, LC3; BT 5.3
     - `TP1002014122 <https://helpguide.sony.net/mdr/2987/v1/en/contents/TP1002014122.html>`__,
       `TP1001997454 <https://helpguide.sony.net/mdr/2987/v1/en/contents/TP1001997454.html>`__
   * - LinkBuds Fit
     - yes
     - —
     - SBC, AAC, LDAC, LC3; BT 5.3
     - `TP1001617589 <https://helpguide.sony.net/mdr/2975/v1/en/contents/TP1001617589.html>`__,
       `TP1001614209 <https://helpguide.sony.net/mdr/2975/v1/en/contents/TP1001614209.html>`__
   * - LinkBuds Open
     - yes
     - —
     - SBC, AAC, LC3; BT 5.3
     - `TP1001304080 <https://helpguide.sony.net/mdr/2964/v1/en/contents/TP1001304080.html>`__,
       `TP1001300700 <https://helpguide.sony.net/mdr/2964/v1/en/contents/TP1001300700.html>`__
   * - LinkBuds S
     - yes
     - —
     - SBC, AAC, LDAC, LC3; BT 5.2
     - `TP1001107941 <https://helpguide.sony.net/mdr/linkbudss/v1/en/contents/TP1001107941.html>`__,
       `TP1000541615 <https://helpguide.sony.net/mdr/linkbudss/v1/en/contents/TP1000541615.html>`__
   * - WF-1000XM5
     - yes
     - —
     - SBC, AAC, LDAC, LC3; BT 5.3
     - `TP1001106279 <https://helpguide.sony.net/mdr/2963/v1/en/contents/TP1001106279.html>`__,
       `TP1000783926 <https://helpguide.sony.net/mdr/2963/v1/en/contents/TP1000783926.html>`__
   * - WF-1000XM6
     - yes
     - —
     - SBC, AAC, LDAC, LC3
     - `F025 <https://helpguide.sony.net/mdr/2985/v1/en/contents/F025_Connecting_with_an_Android_smartphone_using_LE_Audio.html>`__,
       `F055 <https://helpguide.sony.net/mdr/2985/v1/en/contents/F055_Supported_codecs.html>`__
   * - WH-1000XM6
     - yes
     - receive
     - SBC, AAC, LDAC, LC3; BT 5.3
     - `TP1001872731 <https://helpguide.sony.net/mdr/2984/v1/en/contents/TP1001872731.html>`__,
       `TP1002013437 <https://helpguide.sony.net/mdr/2984/v1/en/contents/TP1002013437.html>`__,
       `TP1001863304 <https://helpguide.sony.net/mdr/2984/v1/en/contents/TP1001863304.html>`__
   * - LinkBuds Clip, WF-C710N, ULT WEAR
     - not in guide
     - —
     - SBC, AAC (+ LDAC on ULT WEAR)
     - `LC900 F055 <https://helpguide.sony.net/mdr/2999/v1/en/contents/F055_Supported_codecs.html>`__,
       `TP1001829716 <https://helpguide.sony.net/mdr/2986sa/v1/en/contents/TP1001829716.html>`__,
       `TP1001300235 <https://helpguide.sony.net/mdr/2981/v1/en/contents/TP1001300235.html>`__

The other headphone guides name only classic codecs (SBC, AAC, aptX, aptX HD, LDAC); none mentions
LE Audio or LC3.

.. _supported-models-feature-coverage-by-category:

Feature coverage by category
----------------------------

Which command groups and inquired types each category uses, from captured support-function lists
(PF, GB, ncr) and from category-specific names in the code (``TWS_*`` = true-wireless earbuds,
``HBS_*`` = headband/neckband, ``PAS_*`` = personal audio system = speakers, ``*_FOR_SPEAKER``).
The device's support-function list decides the inquired type (:doc:`models.md <models>`); "Doc" is
where each is laid out.

.. _supported-models-v2-groups:

v2 groups
~~~~~~~~~

Captured lists: earbuds = WF-1000XM5 6.1.0 and WF-C500 1.0.4, speakers = ULT FIELD 3 4100 and ULT
FIELD 5 5600 (all PF). No full v2 list is published for an over-ear, neckband, gaming or party
model; for those the "Tied in code" column gives the category-specific names, and HV-3 reads the
list.

.. list-table::
   :header-rows: 1

   * - Group (table): inquired types
     - Earbuds (captured functions)
     - Speakers (captured functions)
     - Tied in code to a category
     - Doc
   * - CONNECT (1, 2)
     - all
     - all
     - —
     - :doc:`models.md <models>`, U1
   * - COMMON (1): concierge, connection status, codec, upscaling, BLE setup, connection time,
       special mode, phone info
     - ``10``–``17``, ``19``
     - ``10`` ``12`` ``14`` ``18`` ``1B``
     - STEREO_PAIR, PARTY_CONNECT, PARTY_CHAIN\_*, AURACAST\_* (speakers); USB_DONGLE (gaming)
     - :doc:`power-and-common.md <power-and-common>`
   * - POWER (1): battery, L/R, case, power off, keep alive, auto power off, stamina, caring
       charge, BT standby, battery safe mode
     - ``21`` (C500), ``23``, ``25``, ``27``, ``29``, ``2A``
     - ``20`` ``23`` ``27`` ``2C`` ``2D`` ``2E``
     - ``01`` LIGHTING_MODE (speakers)
     - :doc:`power-and-common.md <power-and-common>`
   * - POWER (2): auto standby, caring charge, USB submersion, USB overheat
     - —
     - ``20``
     - ``01`` MONITOR_DURING_CASE_IN (earbuds)
     - :doc:`power-and-common.md <power-and-common>`
   * - UPDT (1)
     - ``32`` (C500), ``34`` (XM5)
     - ``36``
     - ``00`` SINGLE_SPEAKER, ``01`` TWS
     - :doc:`firmware-update.md <firmware-update>`
   * - LEA (1, 2)
     - ``40`` ``42`` ``44``; LE Audio session adds ``47``–``4C`` ``4E`` ``4F`` (XM5); T2 ``60``
       ``61`` ``63``, ``6F`` (LE)
     - —
     - ``40`` TWS\_…, ``41`` HBS\_… (headband/neckband), T2 ``64`` PAS\_… (speakers)
     - :doc:`other-groups.md <other-groups>`
   * - EQEBB (1): preset EQ, EBB, ULT, sound effect, custom EQ
     - ``50``
     - ``54`` ``55``
     - ``53``/``5C`` ULT mode, ``58`` ULT effect assign (ULT line)
     - :doc:`equalizer.md <equalizer>`
   * - NCASM (1)
     - ``6B`` (XM5)
     - —
     - —
     - :doc:`adaptive-sound-control.md <adaptive-sound-control>`
   * - SENSE (1): adaptive control, heart rate
     - ``70`` (XM5)
     - —
     - ``00`` TWS_CANAL_L (earbuds)
     - :doc:`adaptive-sound-control.md <adaptive-sound-control>`
   * - OPT (1): NC optimizer, sound field, TV sound booster
     - —
     - ``83``
     - ``84`` TV_SOUND_BOOSTER, STEREO_PAIR / PARTY_CONNECT (speakers)
     - :doc:`playback-and-audio.md <playback-and-audio>`
   * - ALERT (1)
     - ``90`` ``92`` ``93`` ``94``
     - ``90``
     - alerts ``81`` TV_SOUND_BOOSTER_SETTING_OFF, ``83``/``85`` stamina without lighting
       (speakers)
     - :doc:`system-settings.md <system-settings>`
   * - PLAY (1)
     - ``A1`` (C500), ``A1``/``A2`` (XM5)
     - ``A1`` (3), ``A4`` (5)
     - ``A4`` with FUNCTION_CHANGE (input-switching speakers)
     - :doc:`playback-and-audio.md <playback-and-audio>`
   * - SAR_AUTO_PLAY (1)
     - ``B0`` ``B2`` ``B6``–``B8`` (XM5)
     - —
     - Auto Play profiles (earbuds/headphones, LinkBuds Speaker)
     - :doc:`other-groups.md <other-groups>`
   * - LOG (1)
     - ``C1`` ``C2``
     - ``C1``
     - —
     - :doc:`other-groups.md <other-groups>`
   * - GENERAL_SETTING (1)
     - ``D1`` ``D2`` (XM5)
     - —
     - —
     - :doc:`system-settings.md <system-settings>`
   * - AUDIO (1): connection mode, upscaling, BGM, upmix, classic/LE
     - ``E1`` ``E2`` (C500), ``E2`` ``E7`` (XM5)
     - ``E1``
     - —
     - :doc:`playback-and-audio.md <playback-and-audio>`
   * - SYSTEM (1)
     - ``F1`` ``F3``–``F6`` ``F9`` ``FC`` ``FD`` ``FF`` (XM5)
     - —
     - —
     - :doc:`system-settings.md <system-settings>`, :doc:`speak-to-chat.md <speak-to-chat>`,
       :doc:`nc-amb-button.md <nc-amb-button>`, :doc:`reset-settings.md <reset-settings>`
   * - PERI (2)
     - ``31`` ``32`` (XM5)
     - ``31`` ``32``
     - SPEAKER_ADD / STEREO_PAIR / PARTY\_* / AURACAST\_* (speakers)
     - :doc:`multipoint.md <multipoint>`
   * - VOICE_GUIDANCE (2)
     - ``41`` (C500), ``42`` (XM5)
     - ``43`` ``46`` ``47`` ``48``
     - ``48`` ULT beep (ULT line)
     - :doc:`voice-guidance.md <voice-guidance>`
   * - SAFE_LISTENING (2)
     - ``53`` ``54`` (XM5)
     - —
     - ``50``/``52`` HBS, ``51``/``53`` TWS
     - :doc:`other-groups.md <other-groups>`
   * - PARTY (2): DJ, illumination, karaoke, live karaoke, Auracast receiver
     - —
     - ``70`` (3, 5), ``71`` (5)
     - DJ / illumination / karaoke (``70``–``75``): speakers; Auracast receiver (``76``, ``77``):
       products Sony documents as Auracast receivers (WH-1000XM6, 1000X THE COLLEXION, HG);
       DURING_PARTY_CHAIN / DURING_STEREO_PAIR (speakers)
     - :ref:`other-groups.md <other-groups-party-v2-table-2-speakers>`
   * - SYSTEM (2): wearing, tap, quick access, auto volume, Sony VA, link auto switch, mic,
       function change, USB browser, lighting
     - ``F1`` ``F2`` ``F8`` (XM5)
     - ``FA`` ``FC`` (5)
     - ``F7`` LINK_AUTO_SWITCH_FOR_SPEAKER, ``FB`` USB_BROWSER, ``FE`` LIGHTING_DEFAULT_COLOR
       (speakers); ``F8`` …_FOR_HEADSETS; ``F9`` mic on/off (gaming key type)
     - :doc:`system-settings.md <system-settings>`

.. _supported-models-v1-groups-wh-1000xm234-wf-1000xxm3-wf-sp700nsp800n-wf-h800-wi-sp600n:

v1 groups (WH-1000XM2/3/4, WF-1000X/XM3, WF-SP700N/SP800N, WF-H800, WI-SP600N)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Group
     - Used by
     - Doc
   * - CONNECT, COMMON (battery ``11``/``15``/``18``, codec ``13``, upscaling ``12``, keep alive
       ``23``, power off ``21``)
     - all
     - :doc:`models.md <models>`, :doc:`power-and-common.md <power-and-common>`
   * - VPT, SOUND_POSITION (``41``, ``42``)
     - WH-1000XM2/3, WI-SP600N (GB)
     - :doc:`playback-and-audio.md <playback-and-audio>`
   * - EQEBB (``51``–``53``)
     - all GB v1 models
     - :doc:`equalizer.md <equalizer>`
   * - NCASM, SENSE (``61``–``63``, ``71``)
     - WH-1000XM4 ``62``, ``71`` (PF); GB ambient sound control on WH-1000XM2/3, WF-1000XM3,
       WF-SP800N, WI-SP600N
     - :doc:`adaptive-sound-control.md <adaptive-sound-control>`
   * - OPT (``81``)
     - WH-1000XM2/3/4 (GB)
     - :doc:`playback-and-audio.md <playback-and-audio>`
   * - ALERT, PLAY, SPORTS (``92``, ``A1``, ``B1``)
     - WH-1000XM4 ``A1`` (PF); ``92``, ``B1`` in no capture (HV-3)
     - :doc:`system-settings.md <system-settings>`,
       :doc:`playback-and-audio.md <playback-and-audio>`
   * - LOG, GENERAL_SETTING, AUDIO, SYSTEM (``C1``, ``D1``–``D3``, ``E1``/``E2``, ``F1``–``F6``)
     - WH-1000XM4 list: ``C1 D1 D2 E1 E2 F3 F4 F5 F6`` (PF)
     - :doc:`other-groups.md <other-groups>`, :doc:`system-settings.md <system-settings>`,
       :doc:`playback-and-audio.md <playback-and-audio>`
   * - UPDT (``30``)
     - WH-1000XM4 (PF); WF-1000X, WF-SP700N (CSR, code)
     - :doc:`firmware-update.md <firmware-update>`
   * - PERIPHERAL, VOICE_GUIDANCE (table 2; functions ``38``, ``39``)
     - WH-1000XM4 (PF ``38``, ``39``)
     - :doc:`multipoint.md <multipoint>`, :doc:`voice-guidance.md <voice-guidance>`

.. _supported-models-not-covered-elsewhere:

Not covered elsewhere
~~~~~~~~~~~~~~~~~~~~~

Every v1/v2 opcode is indexed in :doc:`opcodes.md <opcodes>`, and every inquired type above has a
layout in the listed document. What the listed products use and no other document covers is in
:ref:`Uncovered features <supported-models-uncovered-features>`: U1 device-info types ``02``/``04``
(all products), U2 presence-only functions ``15`` and table-2 ``21`` (speakers report ``15``), U3
the captured speaker function sets, U4 gaming assignable values, U5 the model-identification
tables.

.. _supported-models-uncovered-features:

Uncovered features
------------------

Features the listed products use that no other document in ``docs/`` gives a byte layout or
behaviour for. Layouts: ``field (size)``, big-endian, values hex.

.. _supported-models-u1-device-info-firmware-version-and-instruction-guide-all-products:

U1. Device info: firmware version and instruction guide (all products)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``CONNECT_GET_DEVICE_INFO`` types ``02`` and ``04``; :doc:`models.md <models>` gives only ``01``
and ``03``.

.. list-table::
   :header-rows: 1

   * - Message
     - Table
     - Layout
     - Source
   * - GET firmware version
     - 1
     - ``04`` | ``02``
     -
   * - RET firmware version
     - 1
     - ``05`` | ``02`` | n (1, ≤ ``80``) | ASCII (n)
     - length = n + 1, n ≤ 128
   * - GET instruction guide
     - 1
     - ``04`` | ``04``
     - same
   * - RET instruction guide
     - 1
     - ``05`` | ``04`` | n (1) | n × guidance category (1); length = 3 + n
     - bytes outside the enum are dropped (``OUT_OF_RANGE``)

Captures: ULT FIELD 5 ``05 02 04 35 36 30 30`` ("5600"); WF-C500 ``05 02 05 31 2e 30 2e 34``
("1.0.4"); WH-1000XM4 ``05 04 04 30 50 40 60`` (PF).

**Guidance categories** (v1 has the entries marked v1):

.. list-table::
   :header-rows: 1

   * - Byte
     - Name
     - v1
   * - ``00``
     - CHANGE_EARPIECE
     - yes
   * - ``01``
     - CHANGE_EARPIECE_WITH_EARPIECE_ASSISTANT
     -
   * - ``10``
     - WEAR_EARPHONE
     - yes
   * - ``20``
     - PLAY_BUTTON_OPERATION
     - yes
   * - ``30``
     - TOUCH_PAD_OPERATION
     - yes
   * - ``31``
     - FACE_TAP_OPERATION
     -
   * - ``40``
     - MAIN_BODY_OPERATION
     - yes
   * - ``41``
     - FIXED_LEFT_KEY_OPERATION
     -
   * - ``42``
     - FIXED_RIGHT_KEY_OPERATION
     -
   * - ``50``
     - QUICK_ATTENTION
     - yes
   * - ``60``
     - ASSIGNABLE_BUTTON_SETTINGS
     - yes
   * - ``80``
     - SPEAK_TO_CHAT
     -
   * - ``90``
     - TWS_ONE_SIDE_USE
     -
   * - ``A0``
     - AUTO_NC_OPTIMIZER
     -

When the app requests the guide: v1 at protocol ≥ ``5000``; v2 when protocol version ≥
``03001004`` and not ``03002013`` / ``03002014``.

.. _supported-models-u2-support-functions-with-no-message-presence-flags:

U2. Support functions with no message (presence flags)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Function
     - Table
     - Effect
     - Source
   * - ``15`` TUTORIAL_CONTENTS_SELECT_ON_CONCIERGE
     - 1
     - absent and protocol > ``03002014`` → app runs the old tutorial sequence
     -
   * - ``21`` CHARGE_IN_USE
     - 2
     - shows the "charge in use" tips card (``CHARGE_IN_USE``)
     -
   * - ``1B`` DISPLAY_FW_VERSION, ``18`` DEVICE_SPECIAL_MODE, ``14`` BLE_SETUP, ``10``
       CONCIERGE_DATA
     - 1
     - carry messages; see :doc:`power-and-common.md <power-and-common>`
     - —

ULT FIELD 3 and 5 list ``15``; WF-1000XM5 lists ``15``; no capture lists ``21``.

.. _supported-models-u3-speaker-support-function-sets-captured:

U3. Speaker support-function sets (captured)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

:doc:`models.md <models>` lists the bytes; these are the sets real speakers report (PF), with the
document for each:

.. list-table::
   :header-rows: 1

   * - Table
     - Function
     - ULT FIELD 3
     - ULT FIELD 5
     - Document
   * - 1
     - ``10`` ``12`` ``14`` ``18`` ``20`` ``23`` ``27``
     - yes
     - yes
     - :doc:`power-and-common.md <power-and-common>`
   * - 1
     - ``15``
     - yes
     - yes
     - U2
   * - 1
     - ``1B`` DISPLAY_FW_VERSION
     -
     - yes
     - :doc:`power-and-common.md <power-and-common>`
   * - 1
     - ``2C`` CARING_CHARGE, ``2D`` BT_STANDBY, ``2E`` STAMINA
     - yes
     - yes
     - :doc:`power-and-common.md <power-and-common>`
   * - 1
     - ``36`` FW_UPDATE_MTK_TRANSFER_WITH_AC_CONNECTION_CHECK
     - yes
     - yes
     - :doc:`firmware-update.md <firmware-update>` (topology ``00`` SINGLE_SPEAKER)
   * - 1
     - ``54`` SOUND_EFFECT, ``55`` CUSTOM_EQ
     - yes
     - yes
     - :doc:`equalizer.md <equalizer>`
   * - 1
     - ``83`` SOUND_FIELD_OPTIMIZATION
     - yes
     - yes
     - :doc:`playback-and-audio.md <playback-and-audio>`
   * - 1
     - ``90`` FIXED_MESSAGE
     - yes
     - yes
     - :doc:`system-settings.md <system-settings>`
   * - 1
     - ``A1`` (FIELD 3) / ``A4`` (FIELD 5) playback controller
     - yes
     - yes
     - :doc:`playback-and-audio.md <playback-and-audio>`
   * - 1
     - ``C1`` ACTION_LOG_NOTIFIER
     - yes
     - yes
     - :doc:`other-groups.md <other-groups>`
   * - 1
     - ``E1`` CONNECTION_MODE
     - yes
     - yes
     - :doc:`playback-and-audio.md <playback-and-audio>`
   * - 2
     - ``20`` AUTO_STANDBY
     - yes
     - yes
     - :doc:`power-and-common.md <power-and-common>`
   * - 2
     - ``31`` SOURCE_SWITCH_CONTROL, ``32`` device list with CoD
     - yes
     - yes
     - :doc:`multipoint.md <multipoint>`
   * - 2
     - ``43``, ``46``, ``47``, ``48`` voice guidance
     - yes
     - yes
     - :doc:`voice-guidance.md <voice-guidance>`
   * - 2
     - ``70`` DJ_CONTROL
     - yes
     - yes
     - :ref:`other-groups.md <other-groups-party-v2-table-2-speakers>`
   * - 2
     - ``71`` ILLUMINATION
     -
     - yes
     - same
   * - 2
     - ``FA`` FUNCTION_CHANGE, ``FC`` LIGHTING_MODE
     -
     - yes
     - :doc:`system-settings.md <system-settings>`

Raw replies (PF): ULT FIELD 5 table 1
``07 00 14 10 ff 12 ff 14 ff 15 ff 18 ff 1b ff 20 ff 23 ff 27 ff 2c 3a 2d 3d 2e 3e 36 49 54 15 55 16 83 1c 90 ff a4 10 c1 ff e1 1d``,
table 2 ``07 00 0b 20 3b 32 02 31 ff 43 45 46 47 47 46 48 48 70 19 71 1a fa 23 fc 25``; battery
``23 00 5a 03`` (90 %, ``03``), connection mode ``e7 00 00``.

.. _supported-models-u4-gaming-assignable-values-inzone:

U4. Gaming assignable values (INZONE)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Key-assignment values only gaming models use; the layouts are in
:doc:`nc-amb-button.md <nc-amb-button>` (``reference/commands.json``):

.. list-table::
   :header-rows: 1

   * - Enum
     - Byte
     - Name
   * - Function
     - ``70``
     - MIC_MUTE
   * - Function
     - ``71``
     - GAME_UP
   * - Function
     - ``72``
     - CHAT_UP
   * - Preset
     - ``70``
     - CHAT_MIX
   * - Preset
     - ``71``
     - CUSTOM1
   * - Preset
     - ``72``
     - CUSTOM2
   * - Preset
     - ``45``
     - AMBIENT_SOUND_CONTROL_MIC

Mic on/off by operation is ``SYSTEM`` table-2 type ``0B``
(:doc:`system-settings.md <system-settings>`).

.. _supported-models-u5-model-identification-logic:

U5. Model-identification logic
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The tables in :ref:`Model identifiers in the app <supported-models-model-identifiers-in-the-app>`,
:ref:`Auto Play model IDs <supported-models-auto-play-model-ids>` and
:ref:`LE Audio model gates <supported-models-le-audio-model-gates>` are documented only here.

.. _supported-models-non-mdr-tables:

Non-MDR tables
--------------

.. list-table::
   :header-rows: 1

   * - Table (data type)
     - Product line named by the app
     - Who uses it in Sound Connect
     - Evidence
   * - ``MC_NO1`` (``02``, ``12``)
     - Music Center: GATT ``TANDEM_V1_MC_SERVICE`` ``5b833e23``, ``TANDEM_V2_MC_SERVICE``
       ``5b833e21``; UPDT function ``38`` FW_UPDATE_USING_MC_APP hands updates to the Music Center
       app
     - none
     - not handled: default branch, ACK if required, drop
   * - ``SSH`` (``07``, ``27``)
     - home theatre: GATT ``TANDEM_SSH_SERVICE`` ``5b833e25`` and the ``SSH_*`` setup
       characteristics (HDMI/ARC, TV power, ACS)
     - none
     - not handled; ``SSH_*`` characteristics are unused
       (:doc:`ble-and-other-transports.md <ble-and-other-transports>`)
   * - ``ICD`` (``09``, ``19``)
     - IC recorders (name only)
     - none
     - default branch: logged, ACKed, dropped
   * - ``EV`` (``0A``, ``1A``)
     - none (name only)
     - none
     - same
   * - ``COMMON`` (``0D``, ``1D``, ``2D``)
     - shared Tandem family table; ``FW_UPDATE_TANDEM_TRANSFER_USING_COMMON_TABLE`` (``37``) names
       it
     - none: function ``37`` chooses no update library
     - same
   * - ``DJ`` (table ``8``)
     - DJ / party speakers (a table number only, no data type)
     - none; party speakers' DJ control goes over MDR table 2 ``PARTY`` type ``00``/``03``
     - no data-type constant exists
   * - ``LED_BULB`` (table ``B``)
     - LED bulb speakers; ad model ID ``03`` PAS_LSPX, ad prefix ``SONY_LIGHTING`` ``0A 00``
     - none
     - no data-type constant exists
   * - ``TANDEM_NO1`` / ``DATA`` (``00``, ``10``)
     - original Tandem
     - none
     - ACK, drop

No product on US/UK sends these to Sound Connect: the app sends only ``DATA_MDR``,
``DATA_MDR_NO2``, ``LARGE_DATA_MDR`` and ACKs, and the speakers on
the list are driven through MDR (PF ULT FIELD 3/5: table set 2 over ``956C7B26``). The app gives no
further product link for these tables: it only ACKs and drops their frames
(:doc:`models.md <models>`,
:ref:`ble-and-other-transports.md <ble-and-other-transports-other-mdr-data-types>`). Sony requires
ULT FIELD 1, ULT FIELD 7 and ULT TOWER 10 to be updated through Music Center before Sound Connect
works with them (HG index pages,
:ref:`Help-guide facts <supported-models-speakers-and-neck-speakers>`); the protocol Music Center
itself speaks to their old firmware is outside Sound Connect.

.. _supported-models-hardware-verification:

Hardware verification
---------------------

Cells no code, capture or Sony document fixes. Frames per :doc:`transport.md <transport>`, sequence
``00``; send each on the MDR RFCOMM channel after an SDP lookup.

- **HV-1 (Gen)**, rows 8–9, 23, 30, 32–43, 47, 49–50, 53, 56. Send: SDP browse
  (``sdptool records <addr>``), then ``3E 0C 00 00 00 00 02 00 00 0E 3C`` on the channel found.
  Read: ``956C7B26-D49A-4BA8-B03F-B17D393CB6E2`` present → v2 (the app takes it first); only
  ``96CC203E-5068-46AD-B32D-E316F5E069BA`` → v1. Confirm with HV-2's reply length.

- **HV-2 (Version)**, rows 1, 3–5, 7–12, 15, 17–21, 23–24, 30, 32–43, 45–50, 53–56. Send:
  ``3E 0C 00 00 00 00 02 00 00 0E 3C`` (``CONNECT_GET_PROTOCOL_INFO`` ``00 00``). Read: v1:
  ``01 00 hi lo`` (version ``hilo``, must be in the v1 list); v2: ``01 00 v3 v2 v1 v0 t1 t2``
  (version must be in the v2 list; ``t1``/``t2`` ``00`` = table enabled). Any other value:
  Sound Connect 13.4.0 stops with ``UNAVAILABLE_PROTOCOL_VERSION``.

- **HV-3 (FW)**, rows 1–10, 12–13, 15, 17–20, 22–50, 53–56. Send: v2:
  ``3E 0C 00 00 00 00 02 06 00 14 3C`` and ``3E 0E 00 00 00 00 02 06 00 16 3C``
  (``GET_SUPPORT_FUNCTION``, tables 1 and 2). v1: ``3E 0C 00 00 00 00 02 06 00 14 3C``, then, if
  the list has ``30`` FW_UPDATE and the version is ≥ ``4000``, ``3E 0C 00 00 00 00 02 36 09 4D 3C``
  (``UPDT_GET_PARAM`` UPDATE_METHOD). Read: v2 table 1: ``32``/``34``/``35``/``36`` → MTK, ``30`` →
  Tandem, ``38`` → Music Center app; table 2 ``40``/``41``/``42`` (MTK voice guidance) or ``F5``
  (Sony voice assistant) → MTK; none → no update. v1: version < ``4000`` → CSR; else ``37 09 xx``:
  high nibble ``0`` Tandem, ``1`` CSR, ``2`` MTK.

- **HV-4 (LE Audio)**, rows 3, 10, 19 (Sony's guides do not mention LE Audio; GB sees an ``LE_``
  name on 19). Send: the two v2 ``GET_SUPPORT_FUNCTION`` frames above. Read: table 1 ``40`` (TWS),
  ``41`` (HBS) or table 2 ``64`` (PAS speaker) = A2DP + LE Audio unicast/broadcast with CTKD;
  ``43`` = LE Audio without A2DP; table 2 ``62`` = LE Audio connection mode; ``E7`` = classic/LE
  audio switch (:doc:`other-groups.md <other-groups>`).

- **HV-5 (GATT transport, and RFCOMM on 45)**, v2 rows 1–7, 10, 13, 15–19, 27–29, 31, 45–46, 48,
  51–52, 54–55. Send: SDP browse; on 45 also pair it as LE Audio and connect. Read:
  ``443cce33-e85d-4b85-8d53-6e319ede53ae`` present → GATT route 2 (Xperia QTI LE Audio phones).
  GATT route 1 (paired as LE Audio) needs no marker: the GATT service ``5b833e20-…`` in the LE
  device's service list confirms it. On 45, ``956C7B26-…`` in the classic SDP record → RFCOMM too.

- **HV-6 (Instruction guide)**, any v2 ≥ ``03001004``. Send: ``3E 0C 00 00 00 00 02 04 04 16 3C``.
  Read: ``05 04 n`` + n guidance category bytes (U1).

Why these are here: the app has no product table (it reads all of this from the device), Sony's
documents do not state protocol, chip or update library, and no external capture exists for these
models.
