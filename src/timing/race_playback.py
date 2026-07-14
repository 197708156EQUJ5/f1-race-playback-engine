class RacePlayback:

    def __init__(self):
        self.playback_time = 0
        self.playback_speed = 1
        self.next_event_index = 0
        self.lap_end_events = []
        self.driver_statuses = []
