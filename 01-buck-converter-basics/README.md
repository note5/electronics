# How a buck converter works

A switch turns the input on and off very fast. A coil and a capacitor smooth it out. The fraction of time the switch is on sets the output: Vout = D x Vin.

[Blog post](https://ccb-technologies.co.ke/blog/how-a-buck-converter-works) | [Video](https://youtube.com/shorts/ngfiSYRynvU)

![Current path with the switch on and off](images/buck-switching.gif)

![Switch voltage and coil current](images/buck-waveforms.png)

The waveforms are from `buck.py` in [03-hot-plug-simulation](../03-hot-plug-simulation), running at 12 V in and 3 A out.
