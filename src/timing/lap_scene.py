from timing.lap_object import LapObject
from utils.utils import Utils

class LapScene:

    def __init__(self):
        self.lap_count = 0
        self.lap_total = 0
        self.lap_objects: list[LapObject] = []


    def set_lap_count(self, lap_count: int) -> None:
        self.lap_count = lap_count


    def set_lap_total(self, lap_total: int) -> None:
        self.lap_total = lap_total


    def clear_laps(self) -> None:
        self.lap_objects.clear()


    def add_lap_object(self, lap_object: LapObject) -> None:
        driver_id = lap_object.get_driver_id()
        new_position = int(lap_object.get_position())

        current_position = None

        for position, existing_lap_object in enumerate(self.lap_objects):
            if existing_lap_object.get_driver_id() == driver_id:
                current_position = position
                break

        if current_position is not None:
            self.lap_objects.pop(current_position)

        new_position = min(new_position, len(self.lap_objects))
        self.lap_objects.insert(new_position, lap_object)


    def get_lap_info(self) -> str:
        return "{} of {}".format(self.lap_count + 1, self.lap_total)


    def clear_position_deltas(self) -> None:
        for lap_object in self.lap_objects:
            lap_object.set_position_delta(0)


    def to_scene(self) -> None:
        title = Utils.create_scene_object(2, 2, "F1 Race Playback", "#ff0000", "large")
        lap_info = Utils.create_scene_object(2, 32, self.get_lap_info(), "#aa0000", "large")
        scene_objects = {
            "objects": [
                title,
                lap_info
            ]
        }
        y = 62
        for lap_object in self.lap_objects:
            scene_objects["objects"].append(Utils.create_scene_object(2, y, int(lap_object.get_position()) + 1, "#ffffff", "medium"))
            scene_objects["objects"].append(Utils.create_scene_object(26, y, lap_object.get_position_delta(), "#ffffff", "medium"))
            scene_objects["objects"].append(Utils.create_scene_object(50, y, lap_object.get_code(), "#ffffff", "medium"))
            scene_objects["objects"].append(Utils.create_scene_object(90, y, lap_object.get_lap_time(), "#ffffff", "medium"))
            y += 20

        return scene_objects


    def to_debug(self):
        to_str = ""
        for lap_object in self.lap_objects:
            to_str += lap_object.to_debug() + "\n"

        return to_str


