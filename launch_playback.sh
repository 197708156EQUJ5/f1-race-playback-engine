#!/bin/bash

echo "Starting Playback Display"
PYTHONPATH=src ./src/emulator/playback_display.py &
sleep 3
echo "Starting Playback Engine"
PYTHONPATH=src ./src/playback_engine.py -i laps/ -y 2010 -r 2 -s 10
