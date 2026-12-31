# Battery option

> **Not built. Not printed. Not tested.** This is a design draft. The keyer works from USB without it.

![Battery wiring draft](../docs/images/battery-option.png)

The idea is a flat LiPo cell in a deeper case, with a small charger board that also makes 5 V for the CYD. The closed case would measure 90 × 56 × 36.1 mm.

| Part | Size the draft was drawn for |
|---|---|
| LiPo cell with protection circuit | Up to 76 × 40.4 × 6.5 mm |
| Charger and 5 V boost board, USB-C | 22.3 × 20.3 mm |
| Fuse, 2 A | In the battery's positive wire |
| Rocker switch | 9 × 13.5 mm panel hole, up to 16.5 mm deep |

## Open questions

- Does the case print and close without pressing on the cell?
- Does the charger board supply enough current when Wi-Fi is on?
- Is it safe to plug in the CYD's own USB socket while the battery is on? Assume that it is **not**.
- How hot does the charger get inside the closed case?

## If you want to develop it

- Use a cell with a built-in protection circuit, and keep the fuse.
- Check the charge current against the limit of your cell.
- Check polarity with a meter before every first connection.
- Put insulating sheet between the cell and the CYD.
- Charge it in the open, on a surface that cannot burn, and stay with it.

Draft files are in [`hardware/battery-case-not-built`](../hardware/battery-case-not-built).
