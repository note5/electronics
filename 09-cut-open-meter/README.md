# Prepaid meter, cut open in 3D

A 3D model of a prepaid electricity meter that opens up and shows what clicks when the units run out. Everything is drawn by a script in Blender. There are no downloaded models.

Blog post and video coming soon.

![Meter with the cover off](images/cut1-inside.png)

| Part | What it does in the model |
|---|---|
| Shunt | The silver strip on the left. 8.7 A from a 2 kW kettle gives about 3 mV across 350 microohms |
| Chip | Multiplies voltage and current and counts the units down |
| Relay | The coil gets one short pulse and the contacts stay where they are until the next one |

It is a simplified drawing and not a copy of a real meter. The permanent magnet inside the relay is not shown. Never open a real meter, because the terminals stay live even when the units are finished.

## Run it

You need [Blender](https://www.blender.org) 5. The text uses two fonts that come with macOS (Arial Rounded Bold and Menlo), so change the paths on another system.

One frame at half size, 30 seconds into the video:

`blender -b --factory-startup --python make-meter.py -- out 930 931 1 0.5`

The numbers are the output folder, first frame, last frame, step and scale. The whole video is 1627 frames.

- `make-meter.py` builds the meter, moves the parts and the camera
- `cut3d.py` has the building blocks: rounded boxes, cut-outs, wires, coils, screws and light
- `timing.json` says when each spoken line starts, so the parts move with the words

![The contacts apart](images/cut1-gap.png)
