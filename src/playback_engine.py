#!/usr/bin/env python3

import argparse
import json
import sys
import time
from pathlib import Path
from collections import defaultdict

from comms.scene_sender import SceneSender
from timing.lap_end_event import LapEndEvent
from timing.lap_object import LapObject
from timing.lap_scene import LapScene
from utils.utils import Utils

class Engine:
    
    def __init__(self, input_dir, speed, season, rnd):
        self.input_dir = Path(input_dir)
        self.speed = speed
        self.race_timeline = defaultdict(LapEndEvent)
        self.lap_total = 0
        self.lap_count = 0
        self.season = season
        self.rnd = rnd
        self.event_time = 0
        self.lap_scene = LapScene()
        self.scene_sender = SceneSender(endpoint_url="http://localhost:8080/api")

        
    def parse_data(self):
        file_name = "laps_{}_{:0>2}.json".format(self.season, self.rnd)
        try:
            with open(self.input_dir / file_name, "r", encoding="utf-8") as file:
                mrdata = json.load(file)

            race_table = mrdata.get("MRData").get("RaceTable")
            races_json = race_table.get("Races")
            for index, race in enumerate(races_json):
                print("race: year: {} round: {}".format(race.get("season"), race.get("round")))
                
                for lap_json in race.get("Laps"):
                    lap_number = lap_json.get("number")
                    for timing_json in lap_json.get("Timings"):
                        lap_time = timing_json.get("time")
                        driver_id = timing_json.get("driverId")
                        position = timing_json.get("position")
                        lap_time_in_millis = Utils.time_in_millis(lap_time)
                        lap_end_event = self.race_timeline[driver_id]
                        lap_end_event.add_lap(lap_number, lap_time_in_millis, position)
                    self.lap_total = int(lap_number)
            self.lap_scene.set_lap_total(self.lap_total)

        except FileNotFoundError:
            pass


    def lights_out(self):
        lap_count = 0
        previous_lap_order = {}
        while lap_count < self.lap_total:
            lap_order = {}
            #print("lap: {}".format(lap_count + 1))
            for driver_id, lee in self.race_timeline.items():
                lap = lee.get_lap(lap_count)
                if lap is not None:
                    driver = {
                        "driver_id": driver_id,
                        "position": int(lap.get_position()) - 1,
                        "cumulative_time": lap.get_cumulative_time(),
                        "lap_time": lap.get_lap_time(),
                    }
                    lap_order[driver["driver_id"]] = driver

            lap_order = dict(sorted(lap_order.items(), key=lambda item: item[1]["cumulative_time"]))
            self._display_timing_board(lap_count, previous_lap_order, lap_order)
            previous_lap_order = lap_order
            lap_count += 1


    def _display_timing_board(self, lap_count, previous_lap_order, lap_order):
        self.lap_scene.set_lap_count(lap_count)
        self.scene_sender.send("scene", self.lap_scene.to_scene())
        for event_index, value in enumerate(lap_order.values()):
            driver_id = value["driver_id"]
            position = value["position"]

            prev_position = None
            if driver_id in previous_lap_order:
                prev_position = previous_lap_order[driver_id]["position"]

            position_delta = 0

            if prev_position is not None:
                position_delta = prev_position - position

            event_time = value["cumulative_time"]
            delay = event_time - self.event_time
            self.event_time = event_time
            time.sleep(delay / int(self.speed) / 1000)

            if event_index == 0:
                self.lap_scene.clear_position_deltas()

            lap_time = Utils.millis_to_time(value["lap_time"])
            self.lap_scene.add_lap_object(LapObject(str(position), prev_position, position_delta, driver_id, lap_time))
            self.scene_sender.send("scene", self.lap_scene.to_scene())



    def start_sequence(self):
        print()
        print("[*] [ ] [ ] [ ] [ ]")
        time.sleep(1)
        print()
        print("[*] [*] [ ] [ ] [ ] ")
        time.sleep(1)
        print()
        print("[*] [*] [*] [ ] [ ] ")
        time.sleep(1)
        print()
        print("[*] [*] [*] [*] [ ] ")
        time.sleep(1)
        print()
        print("[*] [*] [*] [*] [*] ")
        time.sleep(1)
        print()
        print("[ ] [ ] [ ] [ ] [ ]")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="shows the leader board of any F1 race."
    )
    parser.add_argument(
        "-i",
        "--input-dir",
        help="Directory containing laps_YEAR_ROUND.json files. Default: current directory.",
        required=True,
    )
    parser.add_argument(
        "-s",
        "--speed",
        help="Speed of the timing. Generally for testing purposes.",
        default=1,
        required=False
    )
    parser.add_argument(
        "-y",
        "--season",
        help="The season of the race to playback.",
        required=True
    )
    parser.add_argument(
        "-r",
        "--rnd",
        help="The round of the race to playback.",
        required=True
    )

    if len(sys.argv) < 3:
        parser.print_help()
        sys.exit()

    args = parser.parse_args()

    engine = Engine(input_dir=args.input_dir, speed=args.speed, season=args.season, rnd=args.rnd)
    engine.parse_data()
    #engine.start_sequence()
    engine.lights_out()


