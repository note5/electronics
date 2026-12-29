# 24 V to 5 V converter board

8 to 24 V in, 5 V out at up to 3 A. TPS54331 with an external diode. 66 x 36 mm, two layers, parts on one side, nothing smaller than 0603.

[Blog post](https://ccb-technologies.co.ke/blog/designing-a-24v-to-5v-converter-board) | [Video](https://youtube.com/shorts/Ouv7NK0un8U)

![Board](images/board-spin.gif)

**Status: designed and simulated, not built, not measured.** Rule checks are clean and the netlist matches the parts list. Don't order it without your own review.

| Item | Value | Source |
|---|---|---|
| Input | 8 to 24 V. The chip is destroyed above 30 V | datasheet |
| Output | 4.99 V | calculated |
| Starts, stops at | 7.6 V, 6.6 V | calculated |
| Coil peak at 3 A | 3.4 A, coil saturates at 5.5 A | calculated, parts listing |
| Heat at 24 V in, 3 A out | D2 1.2 W, U1 0.6 W, L1 0.6 W | calculated |

Open points:
- Continuous 3 A at 24 V may run hot. U1 could sit roughly 75 C above room temperature.
- The terminal footprint is Phoenix MKDS 5.08 mm and the listed part is KF128. Check the drawing first.
- Don't remove C1. It is what keeps the input under 30 V when you plug in. See [03-hot-plug-simulation](../03-hot-plug-simulation).

## Files

- `kicad/` is the KiCad 10 project. [Schematic PDF](docs/schematic.pdf)
- `tools/design.py` holds the parts and nets. `tools/build.sh` regenerates the schematic and board from it and runs the checks. It is set up for KiCad on macOS and overwrites edits made by hand.

![Copper areas](images/copper-areas.png)
