# Hardware files

| Path | Use |
|---|---|
| `pcb/fab/CYD_Keyer_gerbers.zip` | Send this to the board maker |
| `pcb/fab/CYD_Keyer_1to1_A4.pdf` | Print at 100% to check that your jacks fit |
| `pcb/fab/CYD_Keyer_schematic.pdf` | Schematic from KiCad |
| `pcb/fab/CYD_Keyer_BOM_MPN.csv` | Parts with maker part numbers. It assumes J3 and J5 are fitted. |
| `pcb/fab/CYD_Keyer_CPL.csv` | Placement file for assembly services |
| `pcb/kicad` | KiCad 10 project |
| `case` | Case by IW1RMM. The STL files are unchanged. |
| `battery-case-not-built` | Untested draft |

The USB opening in the case was sized from photographs by its designer, so check it with your cable. `Case-CYD2USB.scad` shows how the USB openings were made. It needs the original IW1RMM case STLs, which are in [his repository](https://github.com/mfalco1959/IW1RMM_CW_Encoder).

See the [build guide](../docs/build-guide.md).
