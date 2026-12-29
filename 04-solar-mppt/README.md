# Solar panel and MPPT

A 100 W panel wired straight to a 13 V battery gives about 75 W, because the battery holds it at the wrong voltage. A tracker finds the voltage where it gives the most.

[Blog post](https://ccb-technologies.co.ke/blog/why-a-100w-solar-panel-gives-75w) | [Video](https://youtube.com/shorts/XZGGTw-SkSQ)

![Tracker climbing the power curve](images/tracker-climb.gif)

| Panel | Straight to the battery | At the best point |
|---|---|---|
| 25 C, full sun | 75 W | 100 W |
| 65 C, full sun | 76 W | 85 W |

These are simulated and before converter losses. The gain is much smaller on a hot panel.

## Run it

`python3 sim-mppt.py` needs only Python. It fits a single-diode model to typical 100 W panel values, then runs a perturb and observe tracker through a passing cloud. Results go to `data/mppt.json`.

![Sun, cloud and heat](images/panel-sun-cloud-heat.png)
