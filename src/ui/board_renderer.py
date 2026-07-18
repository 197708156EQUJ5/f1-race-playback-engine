import pygame
from typing import List

from utils.constants import Constants
from utils.resources import Utils

class BoardRenderer():

    FONT_PATH = Utils.resource_path(Constants.FONT_PATH)
    
    def __init__(self):
        self.font = pygame.font.Font(self.FONT_PATH, 18)
        self.flag = False
        self.scene_objects: list[dict] = []
  
    def update(self, scene_objects):
        self.scene_objects = scene_objects["objects"]
 
    def draw(self, surface: pygame.Surface):
        self.flag = False
        for scene_object in self.scene_objects:
            object_type = scene_object["type"]
 
            if object_type == "text":
                text_surface = self.font.render(scene_object["text"], True, (255, 100, 255))
                position = scene_object["position"]
                surface.blit(text_surface, (position["x"], position["y"] + 20))

        text_surface = self.font.render("F1 Race Playback", True, (255, 0, 0))
        surface.blit(text_surface, (2, 2))
