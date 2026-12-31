# Before you build the board

Four things to check on the 24 V to 5 V converter before ordering parts: the coil, the capacitors, the size of one loop, and where the heat goes.

| Question | Answer for this board | Blog post |
|---|---|---|
| Which coil? | 10 uH. The current stays between 2.6 and 3.4 A, and the coil is good for 5.5 A | [Read](https://ccb-technologies.co.ke/blog/choosing-the-coil) |
| How much capacitance is really there? | About 45 of the 66 uF on the label. The output dips to 4.60 V when the load jumps | [Read](https://ccb-technologies.co.ke/blog/why-22-uf-is-not-22-uf) |
| How big can the loop be? | It is 27 mm around and adds about 2.5 V. At 80 mm the chip goes over its 30 V limit | [Read](https://ccb-technologies.co.ke/blog/the-loop-that-has-to-stay-small) |
| Where is the heat? | 2.3 W at full load, half of it in the diode | [Read](https://ccb-technologies.co.ke/blog/where-a-converter-loses-power) |

The four blog posts are not up yet. The links will work once they are.

These are calculated or simulated, not measured.

![Coil current for three coils](images/coil-ripple.png)
![Loss in each part](images/losses.png)

## Run it

- `python3 choices.py` needs only Python. It prints the numbers and writes `results/choices.json`. It uses the converter model in `../03-hot-plug-simulation/buck.py`.
- `python3 make-charts.py` redraws the charts. It needs matplotlib.

Assumed, not from a datasheet: the shape of the coil's saturation curve, how much capacitance is left at voltage, 0.6 nH per mm of loop, 20 ns switching edges, and a 20 milliohm second switch.
