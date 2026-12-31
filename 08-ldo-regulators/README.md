# LDO regulators

Five questions about the small regulators on my boards, answered with arithmetic.

| Question | Answer |
|---|---|
| Can a 1 A regulator give 1 A? | Not from 5 V. It would get 170 C hotter. In a box at 40 C it is good for about 0.5 A |
| One regulator or two? | At the highest load, two chips get 95 and 75 C hotter. One would get 170 C hotter and shut off |
| When does a battery board lose its 3.3 V? | When the cell is below 3.5 V while the radio sends. At 3.3 V in, 3.1 V comes out |
| What drains a sleeping board? | The regulator. 5 mA for itself empties 2000 mAh in 17 days, 60 uA in about 3.5 years |
| How do two resistors set the voltage? | 1.24 x (1 + 100k / 47k) = 3.88 V. With 1% resistors it lands between 3.79 and 3.97 V |

Everything here is calculated, not measured.

![Chip temperature against current](images/ldo-heat.png)
![Sleep current](images/ldo-sleep.png)

## Run it

- `python3 ldo.py` needs only Python. It prints the numbers and writes `results/ldo.json`.
- `python3 make-charts.py` redraws the charts. It needs matplotlib.

From the datasheets: AMS1117-3.3, AP7361C-33 in SO-8EP, TPS7A0233 and MIC29302. The heat number, 100 C per watt, is for the test board in the datasheet. Yours will be different.

My own estimates: the load of each half of the board, 0.15 A while the radio sends, and 6 uA for the rest of the board while it sleeps.
