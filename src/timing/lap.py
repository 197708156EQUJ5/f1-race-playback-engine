class Lap:

    def __init__(self, lap_number, lap_time, position, cumulative_time):
        self.lap_number = lap_number
        self.lap_time = lap_time
        self.position = position
        self.cumulative_time = cumulative_time


    def get_cumulative_time(self):
        return self.cumulative_time


    def get_lap_time(self):
        return self.lap_time


    def get_position(self):
        return self.position


