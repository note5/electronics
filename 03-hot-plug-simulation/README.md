# Plugging in 24 V

The cable acts as a small coil. When it meets empty input capacitors the voltage overshoots and rings. One electrolytic capacitor with some internal resistance fixes it.

[Blog post](https://ccb-technologies.co.ke/blog/why-plugging-in-24v-can-kill-a-chip) | [Video](https://youtube.com/shorts/Wt4wFtmjkhs)

![Voltage at the chip with and without C1](images/hotplug-24v.png)

| Test | Peak at the chip (limit 30 V) |
|---|---|
| 24 V, no C1 | 39.1 V |
| 24 V, with C1 | 26.4 V |
| 24 V, with C1, 0.3 uH cable | 26.2 V |
| 24 V, with C1, 3 uH cable | 24.9 V |
| 12 V, no C1 | 19.6 V |
| 12 V, with C1 | 13.2 V |

These are simulated, not measured.

## Run it

- `python3 hotplug.py` needs [ngspice](https://ngspice.sourceforge.io). Cable: 1 uH and 50 milliohm for 1 m. Ceramics: 4 uF left of each 10 uF at 24 V.
- `python3 buck.py` needs only Python. It is a switching model of the converter: start-up, load step, ripple and loop stability. The chip's slope compensation is assumed.

![Load step](images/load-step.png)
