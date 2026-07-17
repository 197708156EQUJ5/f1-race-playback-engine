#!/usr/bin/env python3

import argparse
import json
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict

from timing.lap_end_event import LapEndEvent

class LeaderBoard:
    
    def __init__(self, input_dir, speed, season, rnd):
        self.input_dir = Path(input_dir)
        self.speed = speed
        self.race_timeline = defaultdict(LapEndEvent)
        self.lap_total = 0
        self.season = season
        self.rnd = rnd
        self.event_time = 0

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
                        lap_time_in_millis = self._time_in_millis(lap_time)
                        lap_end_event = self.race_timeline[driver_id]
                        lap_end_event.add_lap(lap_number, lap_time_in_millis, position)
                    self.lap_total = int(lap_number)

        except FileNotFoundError:
            pass

    def lights_out(self):
        lap_count = 0
        previous_lap_order = {}
        while lap_count < self.lap_total:
            delay_time = 10000000
            lap_order = {}
            print("lap: {}".format(lap_count + 1))
            for driver_id, lee in self.race_timeline.items():
                lap = lee.get_lap(lap_count)
                if lap is not None:
                    driver = {
                        "driver_id": driver_id,
                        "cumulative_time": lap.get_cumulative_time(),
                        "lap_time": lap.get_lap_time(),
                    }
                    lap_order[driver["driver_id"]] = driver

            lap_order = dict(sorted(lap_order.items(), key=lambda item: item[1]["cumulative_time"]))
            self._display_timing_board(previous_lap_order, lap_order)
            previous_lap_order = lap_order
            lap_count += 1

#    def lights_out(self):
#        lap_count = 0
#        while lap_count < len(self.laps):
#
#            print()
#            print("lap #: {}".format(lap_count))
#            lap_time = self.laps[lap_count].get_lap_time()
#            current_time = 0
#            lap_time_in_millis = self._time_in_millis(lap_time)
#            delay = lap_time_in_millis - current_time
#            current_time = lap_time_in_millis
#            #time.sleep((delay / (int(self.speed))) / 1000)
#
#            for driver_id in self.laps[lap_count].get_drivers():
#                driver_timing = self.drivers[driver_id][lap_count]
#                print("{} {} {}".format(driver_timing.get_position(), self._get_code(driver_id), 
#                    driver_timing.get_lap_time()))
#
#            #for timing in timings:
#            #    lap_time = timing.get_lap_time()
#            #    lap_time_in_millis = self._time_in_millis(lap_time)
#            #    delay = lap_time_in_millis - current_time
#            #    current_time = lap_time_in_millis
#            #    time.sleep((delay / (int(self.speed))) / 1000)
#            #    print("{} {} {}".format(timing.get_position(), self._get_code(timing.get_driver_id()), 
#            #        lap_time))
#            lap_count += 1

    def _time_in_millis(self, duration_string):
        t = datetime.strptime(duration_string, "%M:%S.%f")
        delta = timedelta(hours=t.hour, minutes=t.minute, seconds=t.second, microseconds=t.microsecond)

        return int(delta.total_seconds() * 1000)


    def _millis_to_time(self, time_millis: int) -> str:
        hours, remainder = divmod(time_millis, 3_600_000)
        minutes, remainder = divmod(remainder, 60_000)
        seconds, millis = divmod(remainder, 1_000)

        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}.{millis:03d}"
        
        return f"{minutes:02d}:{seconds:02d}.{millis:03d}"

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

    def _get_code(self, driver_id):
        code = ""
        if "_" in driver_id:
            idx = driver_id.index("_")
            code = driver_id[0:1] + "" + driver_id[idx+1:idx+3]
        else:
            code = driver_id[0:3]

        return code.upper()

    def _display_timing_board(self, previous_lap_order, lap_order):
        for index, value in enumerate(lap_order.values()):
            driver_id = value["driver_id"]
            prev_position = None
            if previous_lap_order:
                prev_position = list(previous_lap_order.keys()).index(driver_id)
            position_changed = "\u25B7  "
            if prev_position is not None:
                index_change = abs(prev_position - index)
                if prev_position > index:
                    position_changed = "\u25B2 {}".format(index_change)
                elif prev_position < index:
                    position_changed = "\u25BC {}".format(index_change)

            event_time = value["cumulative_time"]
            delay = event_time - self.event_time
            self.event_time = event_time
            time.sleep(delay / self.speed / 1000)
            lap_time = self._millis_to_time(value["lap_time"])
            #print("{:0>2} {} {} {}".format(index + 1, position_changed, self._get_code(driver_id), value["cumulative_time"]))
            print("{:0>2} {} {} {}".format(index + 1, position_changed, self._get_code(driver_id), lap_time))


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

    leader_board = LeaderBoard(input_dir=args.input_dir, speed=args.speed, season=args.season, rnd=args.rnd)
    leader_board.parse_data()
    #leader_board.start_sequence()
    leader_board.lights_out()


