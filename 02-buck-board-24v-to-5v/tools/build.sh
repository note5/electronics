#!/bin/bash
# Schematic -> netlist check -> ERC -> board -> DRC. Usage: tools/build.sh
cd "$(dirname "$0")/.."; K=/Applications/KiCad/KiCad.app/Contents; C=$K/MacOS/kicad-cli; N=kicad/buck-5v3a; mkdir -p out
python3 tools/gen_sch.py; $C sch export netlist --format kicadxml -o out/net.xml $N.kicad_sch >/dev/null; python3 tools/check_net.py out/net.xml || exit 1
$C sch erc --severity-all -o out/erc.rpt $N.kicad_sch | grep -i violation; $K/Frameworks/Python.framework/Versions/3.9/bin/python3 tools/gen_pcb.py 2>&1 | grep -v 'memory leak' || exit 1
$C pcb drc --severity-all --schematic-parity --refill-zones --save-board -o out/drc.rpt $N.kicad_pcb | grep -iE 'violation|unconnected|parity|error'
