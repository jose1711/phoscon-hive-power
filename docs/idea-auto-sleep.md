# Idea: external auto-sleep (not built, not tested)

A forgotten lamp that is "off" but awake draws ~11 mA. The hardware can sleep at 36 µA, triggered by a
long press. An external circuit could do the press automatically.

**Principle:** a TPL5110 timer wakes a small MCU periodically (up to ~2 h). The MCU measures the lamp
current with an INA219. If the lamp is "off, awake" (~11 mA), it holds the lamp's push switch for the
long-press time through an optocoupler, then pulls DONE so the TPL5110 cuts power to the MCU.

Measure the **average over at least 1 s**, not a single sample: the awake standby swings between
~4 and ~17 mA with peaks to ~25 mA (Zigbee), which would otherwise land in the wrong row.

| averaged current | state | action |
|---|---|---|
| < 0.1 mA (36 µA) | asleep | nothing |
| ~1-5 mA | 8 s listen window after a press (~1.8 then ~3.8 mA) | nothing |
| ~8-16 mA (~11 mA) | off, awake | long press, then DONE |
| anything else | in use or unknown | nothing |

Notes:
- Power the helper before the shunt, or the MCU measures itself.
- The TPL5110 must fully disconnect the MCU board; do not rely on dev-board deep sleep (0.5-10 mA).
  Remove power LEDs on the breakouts.
- Pull DONE only after the press finishes. The long press works only in brightness mode; a miss is
  retried on the next cycle.
- The lamp cannot be woken by this circuit; waking stays manual (press, then turn).
- Estimated standby with such a mod: ~40-90 µA, limited then by Li-ion self-discharge.

Status: only a concept.
