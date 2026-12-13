# Method

- **Meter:** Nordic Power Profiler Kit II (PPK2) in **source meter mode**, replacing the battery.
- **Voltage:** set on the PPK2 (4.2 V / 3.7 V). It was **not measured at the lamp terminals**; lead drop
  is estimated at ~75 mΩ, so the lamp sees slightly less (matters near UVLO).
- **Cell for reference:** 18650 BAK H18650CIL A02, nominal 2600 mAh, measured ~2400 mAh (07/2025).
  Behind the cell sits a charging circuit.
- **Control:** the lamp is controlled from Home Assistant over Zigbee (ZHA, SkyConnect coordinator).
- **Firmware:** the lamp reports version `0x00200018` to ZHA (read in 12/2026, after the measurements).
  The [deCONZ OTA firmware list](https://github.com/dresden-elektronik/deconz-rest-plugin/wiki/OTA-Image-Types---Firmware-versions)
  lists `0x0020001B` as the only (and so latest) observed Hive version, i.e. the measured lamp is probably not on
  the newest firmware. ZHA offers no update for it, and what changed between the two versions is unknown, so
  standby behaviour may differ on newer firmware.
- **Files** (`ppk/`): `Timestamp(ms),Current(uA)`, 10 kHz.
  - `off_no_sleep.csv.gz`: first 120 s of a 600 s recording (cut to save space; the mean after the first 6 s
    is the same, 11.2 mA): lamp lit ~5 s, then switched off, joined to the network.
  - `deepsleep_wake.csv.gz`: 114 s, deep sleep and wake-up sequence.
  - `rgb_ww_cw_off.csv.gz`: not analysed yet (starts at ~187 mA).
  - `current_by_brightness.csv`: values read from the PPK2 (averages).
- **Limits:** one lamp, one cell, firmware version recorded only afterwards, long-press length is by hand (~6 s),
  the push switch is not in the current path, so its timing is not captured.
