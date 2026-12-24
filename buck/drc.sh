#!/bin/sh
# usage: drc.sh DIR  -> DIR/*.kicad_pcb.json, eight at a time
cd "$1" && ls *.kicad_pcb | xargs -P 8 -n 1 sh -c '/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli pcb drc --format json --severity-all -o "$0.json" "$0" >/dev/null 2>&1'
