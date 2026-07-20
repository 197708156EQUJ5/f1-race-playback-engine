class LapObject:

    def __init__(self, position, prev_position, position_delta, driver_id, lap_time):
        self.position = position
        self.prev_position = prev_position
        self.position_delta = position_delta
        self.driver_id = driver_id
        self.lap_time = lap_time


    def get_position(self) -> str:
        return self.position


    def get_prev_position(self) -> int:
        return self.prev_position


    def get_position_delta(self) -> str:
        return self.position_delta


    def set_position_delta(self, delta: int) -> None:
        self.position_delta = delta


    def get_driver_id(self) -> str:
        return self.driver_id


    def get_code(self) -> str:
        code = ""
        if "_" in self.driver_id:
            idx = self.driver_id.index("_")
            code = self.driver_id[0:1] + "" + self.driver_id[idx+1:idx+3]
        else:
            code = self.driver_id[0:3]

        return code.upper()


    def get_lap_time(self) -> str:
        return self.lap_time


    def update_prev_position(self):
        self.prev_position = self.position


    def to_debug(self) -> str:
        return "pp: {} pos: {} {} {} {}    {}".format(self.prev_position, self.position, self.position_delta, 
            self.get_code(), self.lap_time, self.driver_id)


