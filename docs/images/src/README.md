# How the pictures are made

All pictures in this project are drawn from the KiCad board, the case STL files and the firmware's own screens.

1. Export the board: `kicad-cli pcb export glb hardware/pcb/kicad/CYD_Keyer.kicad_pcb -o board.glb`
2. Render the firmware screens with `firmware/tools/check-display.py` and save them as `s0-0.png`, `s0-1.png` and so on (theme, then page).
3. Render each 3D scene with Blender and `render_3d.py`.
4. Run `draw.py`, then `to_png.py`.

The CYD, speaker and jacks are simplified models. The jack follows the XKB PJ-324M0 drawing.
