from timing.lap import Lap

class LapEndEvent:

    def __init__(self):
        self.cumulative_time = 0
        self.laps = []

    def add_lap(self, lap_number, lap_time, position):
        self.cumulative_time += lap_time
        self.laps.append(Lap(lap_number, lap_time, position, self.cumulative_time))

    def get_lap(self, lap_index):
        if lap_index + 1 > len(self.laps):
            return None
        return self.laps[lap_index]


