# Phoscon Hive: power measurements

Current measurements of the [Phoscon Hive](https://phoscon.de/en/hive) (dresden elektronik, SKU 600111),
a battery-powered Zigbee RGB+CCT lamp with a single 18650 cell.

**Headline:** a lamp that is switched *off* over Zigbee still draws **~11.2 mA** and has no automatic
sleep, not even after 10+ hours (observed by the author, not recorded: the longest recording here is 2 minutes). A full cell is empty in about a week. The hardware can do
**36 µA** (deep sleep), so the 11 mA standby is a firmware decision, not a hardware limit.

![standby](figures/standby.png)

## Results

### Battery current at 100 % brightness

| channel | 4.2 V | 3.7 V | I ratio | power 4.2 V | power 3.7 V |
|---|---|---|---|---|---|
| red   | 270.1 mA | 310.6 mA | 1.150 | 1134 mW | 1149 mW |
| blue  | 340.7 mA | 397.6 mA | 1.167 | 1431 mW | 1471 mW |
| green | 364.7 mA | 427.7 mA | 1.173 | 1532 mW | 1583 mW |
| CW    | 328.7 mA | 382.8 mA | 1.165 | 1381 mW | 1416 mW |
| WW    | 330.8 mA | 384.2 mA | 1.161 | 1389 mW | 1422 mW |

Current at 4.2 V for other brightness levels: [`ppk/current_by_brightness.csv`](ppk/current_by_brightness.csv)
![brightness](figures/brightness.png)

### Other

| what | value |
|---|---|
| Standby (light off via Zigbee, joined) | **11.2 mA** mean, periodic Zigbee peaks ~20-25 mA |
| Standby duration tested | no auto-sleep after 10+ hours (observed, not recorded; recording here: 2 min) |
| Boot inrush | ~150 mA peak |
| Deep sleep | **36 µA** |
| Under-voltage lockout (falling, 1 % load) | **3.57 V** |
| Green channel at 3.6 V | shuts off above ~90 % brightness (~400 mA), supply lead drop pulls the cell below UVLO |
| Channels | measured one at a time; highest single-channel load = green 100 %. RGB colours can be mixed, but the app cannot switch on cold and warm white at the same time. Mixed colours were not measured |

### Runtime vs. manufacturer figures

Usable capacity ~2050-2150 mAh (cell ~2400 mAh, cutoff 3.57 V leaves 10-15 %).

| mode | manufacturer | avg. current | computed |
|---|---|---|---|
| full brightness (white) | 7 h | ~360 mA | 5.7-6 h |
| 50 % | not stated | ~180 mA | 11.5-12 h |
| 10 % | not stated | ~65 mA | 32-33 h |
| 1 % | > 50 h | ~35 mA | 59-61 h |
| off, in network | not stated | 11.2 mA | **~7.5-8 days** |

The manufacturer also quotes a range of 14-30 h without stating the brightness, so it cannot be
compared with a single row.

### Deep sleep and wake-up

![deepsleep](figures/deepsleep_wake.png)

- Long press (~6 s, in brightness mode) puts the lamp to deep sleep: ~2 s wind-down, then **36 µA**.
- A press wakes the MCU for **8 s** (~1.8 mA, then ~3.8 mA) with the radio probably off (judging by
  the current alone). It listens for a knob
  turn (either direction). Without it, it returns to deep sleep after ~8.2 s.
- A turn within the window boots the lamp; ~3 s later the current is back to ~28 mA (lit), so it is probably
  back online, but the network state was not observed.
- So in deep sleep the lamp is probably unreachable over Zigbee and can only be woken by hand.

## Interpretation

- Switching LED drivers (the photos show 5 inductors, probably one boost stage per channel): current
  rises faster than 1/V, power stays almost constant.
- The brightness curve is non-linear and very similar in all channels (the 50 % current is 49.6-51.9 % of the
  100 % current in all five channels), so it is probably the level to PWM mapping, not measurement error.
- The ~30 mA at 1 % = ~11 mA electronics (radio always on) + ~19 mA LED and driver.
- The lamp reports itself as a Zigbee end device with `MainsPowered | RxOnWhenIdle`, which keeps the radio on
  and hides the battery state in ZHA/Hue.

## Practical tips

- **"Off" is not "saving".** Switched off in the app, the lamp still draws ~11 mA and is empty in about a week.
  If you want to save energy, **put it into deep sleep** with a long press (~6 s, in brightness mode): 36 µA.
  Waking it is manual (press, then turn within 8 s), and it cannot be controlled from Home Assistant while asleep.
- **Cheapest light:** **red at 1 %** is the most economical setting (28.7 mA at 4.2 V, against 31-34 mA for the
  other channels at 1 %). The brightness curve does not start at zero, so going below ~10 % saves little
  (red: 52.4 mA at 10 %, 28.7 mA at 1 %).
- **Full brightness is the most expensive per channel:** green at 100 % is the highest load measured
  (365 mA at 4.2 V, 428 mA at 3.7 V).
- **Keep the cell charged:** the lamp shuts down at ~3.57 V. Near the cut-off, high brightness in green can drop
  the supply below it and switch the lamp off early.
- **Advanced:** if you often forget to put it to sleep, you could consider a small external timer circuit that wakes
  up now and then, checks the lamp's current and presses the lamp's button for it. It is only an idea, not built
  or tested: [docs/idea-auto-sleep.md](docs/idea-auto-sleep.md). A software alternative that only tells you when to
  do it is the Home Assistant automation below.

## Hardware notes

- **No battery, no light:** the lamp does not switch on without the cell inserted, so it cannot run from USB alone.
- **Battery connector:** the cell is attached through a 2-pin JST 2.0 mm connector on the Main LED board, so the
  18650 is easy to replace or to swap for a bench supply (how the PPK2 was connected here).
- **How this was derived:** the hardware description below was produced by an LLM (Claude) purely from photos
  of the boards. Nothing was verified by probing, schematics or datasheets, so treat it as an informed guess.
- **Main LED board** ("DEKO Main LED Rev01"): 6 RGB 5050 LEDs and 12 white 2835 LEDs (alternating warm and
  cold) in a ring, the rotary encoder with push switch in the centre.
- On the back: 5 inductors ("100", 10 µH), each next to a small SOT-23 IC and a Schottky diode, probably
  one boost stage per LED channel (R, G, B, CW, WW). A QFN IC with a small crystal and a meander
  PCB antenna is probably the MCU with radio (marking not readable). A black foam pad covers a larger
  component and cannot be removed without damage.
- **Lower board** (green): micro-USB, charger IC (probably IC401), the FFC cable to the Main LED board and two
  pads for the cell contacts.
- Label: FCC ID XVV-HIVE, IC 8720A-HIVE, USB 5 V max 1.3 A, IP20.
- Not verified: exact MCU, which pins of the encoder are the switch, what wakes the MCU from deep sleep
  (switch or encoder).
- Photos (identifiers on the label are blacked out):
  [opened case](docs/photos/hive_top.jpg), [label](docs/photos/hive_bottom.jpg),
  [Main LED board, front](docs/photos/mainboard_top.jpg), [back](docs/photos/mainboard_bottom.jpg),
  [lower board](docs/photos/charging_board.jpg)

## Control from Home Assistant

Two ways to use the lamp in Home Assistant:

- **Zigbee:** the [ZHA integration](https://www.home-assistant.io/integrations/zha/) with a Zigbee coordinator
  (here a Home Assistant SkyConnect). The lamp joins the network as a normal light. Its radio has to stay on
  (hence the ~11 mA standby above). It reports itself as mains powered, so ZHA does not create a battery sensor
  by default. A small custom ZHA quirk that clears the MainsPowered flag fixes that and the battery percentage
  shows up (method described in the
  [HA community thread](https://community.home-assistant.io/t/phoscon-hive-no-battery-status/729918/10)).
- **Bluetooth LE:** the custom integration
  [jose1711/phoscon-hive-ble](https://github.com/jose1711/phoscon-hive-ble), which talks to the lamp
  directly over BLE, no gateway and no Zigbee network needed.
  - The lamp accepts **one BLE client at a time**. If the Phoscon phone app connects in the background, it takes
    the slot and the entity in Home Assistant becomes unavailable. Close or disable the app.

An example automation that warns when the lamp is off but still awake (draining ~11 mA) is in
[docs/ha-automation-idle-awake.yaml](docs/ha-automation-idle-awake.yaml).

In deep sleep (36 µA) neither path works: the lamp is unreachable until it is woken by hand (press, then turn).

## Public context

- Manufacturer calls it a "battery powered rxOnWhenIdle=true end device":
  [deconz-rest-plugin#6521](https://github.com/dresden-elektronik/deconz-rest-plugin/pull/6521)
- MainsPowered flag and missing battery state, ZHA quirk workaround:
  [forum.phoscon.de/t/hive-no-battery-status/4874](https://forum.phoscon.de/t/hive-no-battery-status/4874)
- Drain on old firmware (~10 h), fixed by a 2023 update:
  [forum.phoscon.de/t/phoscon-hive-is-here/2730](https://forum.phoscon.de/t/phoscon-hive-is-here/2730?page=3)
- Manual: <https://future.phoscon.de/en/hive/mancon>, tech spec: <https://future.phoscon.de/en/hive/techspec>

## Idea (not built)

A tiny external circuit that puts a forgotten lamp to deep sleep: [docs/idea-auto-sleep.md](docs/idea-auto-sleep.md).

## Repository

- [`METHOD.md`](METHOD.md): how it was measured and its limits
- `ppk/`: raw PPK2 exports (`Timestamp(ms),Current(uA)`, gzipped) and the brightness table
- `scripts/plot.py`: regenerates `figures/` from `ppk/`  (needs numpy, matplotlib)

No firmware or OTA images are included.
