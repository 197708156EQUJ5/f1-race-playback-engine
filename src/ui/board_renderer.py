import pygame
from typing import List

from utils.constants import Constants
from utils.resources import Utils

class BoardRenderer():

    FONT_PATH = Utils.resource_path(Constants.FONT_PATH)
    
    def __init__(self):
        self.fonts = {
            "small": pygame.font.Font(self.FONT_PATH, 12),
            "medium": pygame.font.Font(self.FONT_PATH, 16),
            "large": pygame.font.Font(self.FONT_PATH, 18)
        }
        self.scene_objects: list[dict] = []
  
    def update(self, scene_objects) -> None:
        self.scene_objects.clear()
        self.scene_objects = scene_objects["objects"]
 
    def draw(self, surface: pygame.Surface) -> None:
        for scene_object in self.scene_objects:
            object_type = scene_object["type"]
 
            if object_type == "text":
                self.draw_text(surface, scene_object)


    def draw_text(self, surface: pygame.Surface, scene_object: dict) -> None:
        print("scene_object: {}".format(scene_object))
        font_size = scene_object.get("fontSize", "small")
        font = self.fonts.get(font_size, self.fonts["small"])
        color = scene_object.get("color", "#ffffff")

        print("scene text: {}".format(scene_object["text"]))

        text_surface = font.render(str(scene_object["text"]), True, color)

        position = scene_object["position"]
        surface.blit(text_surface, (position["x"], position["y"]))
